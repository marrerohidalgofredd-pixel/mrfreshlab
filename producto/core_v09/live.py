"""Seguimiento de mercado en curso. Exclusivamente paper trading local."""
from __future__ import annotations

import json
import sqlite3
from contextlib import closing
import threading
import time
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app import (FEE, INITIAL_CASH, MAX_DAILY_LOSS, MAX_TOTAL_LOSS, MAX_LOSS_STREAK, MAX_EXPOSURE,
                 STOP_PCT, WARMUP, Simulation, opinions)
from analytics import agent_stats, regime, trade_stats, update_outcomes

BASE_URL = "https://data-api.binance.vision"
POLL_SECONDS = 30


def fetch_market():
    """Últimas velas cerradas y precio público actual. Nunca entrega órdenes."""
    def get(path, params):
        url = BASE_URL + path + "?" + urlencode(params)
        req = Request(url, headers={"User-Agent": "MrfreshTradingFloor/0.3"})
        try:
            with urlopen(req, timeout=12) as response:
                return json.load(response)
        except (HTTPError, URLError, TimeoutError, ValueError) as exc:
            raise RuntimeError(f"Fallo al consultar datos públicos: {exc}") from exc

    raw = get("/api/v3/klines", {"symbol": "BTCUSDT", "interval": "1h", "limit": 100})
    latest = get("/api/v3/ticker/price", {"symbol": "BTCUSDT"})
    now = int(time.time() * 1000)
    candles = []
    if not isinstance(raw, list) or not isinstance(latest, dict):
        raise RuntimeError("Respuesta inesperada de Binance")
    for row in raw:
        if int(row[6]) >= now:
            continue
        candle = {"time": int(row[0]), "open": float(row[1]),
                  "high": float(row[2]), "low": float(row[3]),
                  "close": float(row[4]), "volume": float(row[5])}
        if not (candle["low"] > 0 and candle["low"] <= min(candle["open"], candle["close"])
                and candle["high"] >= max(candle["open"], candle["close"])):
            raise RuntimeError("Binance devolvió una vela inválida")
        candles.append(candle)
    price = float(latest["price"])
    if len(candles) < WARMUP or not 0 < price < 100_000_000:
        raise RuntimeError("Datos de mercado insuficientes o precio inválido")
    return candles, price, now


class LiveSimulation(Simulation):
    live = True
    source = "BINANCE · SEGUIMIENTO VIRTUAL"

    def __init__(self, db_path, market_fn=fetch_market):
        self.lock = threading.RLock()
        self.db_path = db_path
        self.market_fn = market_fn
        with closing(sqlite3.connect(self.db_path)) as conn, conn:
            conn.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, session TEXT, kind TEXT, payload TEXT)")
            conn.execute("CREATE TABLE IF NOT EXISTS live_state (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL)")
            row = conn.execute("SELECT payload FROM live_state WHERE id=1").fetchone()
        if row:
            saved = json.loads(row[0])
            for key, value in saved.items():
                setattr(self, key, value)
            self.status = "Recuperando datos de mercado…"
        else:
            self.session = datetime.now(timezone.utc).isoformat()
            self.cash = INITIAL_CASH
            self.btc = 0.0
            self.stop = None
            self.entry = None
            self.day = None
            self.day_start = INITIAL_CASH
            self.blocked = False
            self.paused = False
            self.last_seen = None
            self.last_price = 0.0
            self.last_checked = None
            self.trades = []
            self.decisions = []
            self.equity_points = []
            self.peak_equity = INITIAL_CASH
            self.max_drawdown_pct = 0.0
            self.last_equity = INITIAL_CASH
            self.loss_streak_baseline = 0
            self.status = "Conectando a Binance…"
        # Compatibilidad con sesiones guardadas por v0.2.
        self.last_equity = getattr(self, "last_equity", self.cash + self.btc * getattr(self, "last_price", 0))
        self.loss_streak_baseline = getattr(self, "loss_streak_baseline", 0)
        self.poll_once()

    def persist(self):
        keys = ("session", "cash", "btc", "stop", "entry", "day", "day_start", "blocked",
                "paused", "last_seen", "last_price", "last_checked", "trades", "decisions",
                "equity_points", "peak_equity", "max_drawdown_pct", "last_equity", "loss_streak_baseline")
        payload = json.dumps({key: getattr(self, key) for key in keys}, ensure_ascii=False)
        with closing(sqlite3.connect(self.db_path)) as conn, conn:
            conn.execute("INSERT INTO live_state(id,payload) VALUES(1,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload", (payload,))

    def toggle_pause(self):
        with self.lock:
            self.paused = not self.paused
            self.persist()
            return self.state()

    def poll_once(self):
        try:
            history, price, timestamp = self.market_fn()
        except (RuntimeError, ValueError, KeyError, IndexError) as exc:
            with self.lock:
                self.status = str(exc)[:200] + ". Reintento automático."
                return self.state()
        with self.lock:
            if not history or price <= 0 or not 0 < timestamp <= int(time.time() * 1000) + 10_000:
                self.status = "Datos de mercado inválidos. Reintento automático."
                return self.state()
            previous_seen = self.last_seen
            self.last_price, self.last_checked = price, timestamp
            latest = history[-1]["time"]
            if previous_seen is None:
                # Primer arranque: no se opera sobre una señal del pasado.
                self.last_seen = latest
                self.status = "Conectado. Esperando una nueva vela cerrada."
            date = datetime.fromtimestamp(timestamp / 1000, timezone.utc).date().isoformat()
            if self.day != date:
                self.day = date
                self.day_start = self.last_equity
                self.blocked = False
                self.loss_streak_baseline = trade_stats(self.trades, self.last_equity, self.peak_equity)["current_loss_streak"]
            equity = self.cash + self.btc * price
            if (equity <= self.day_start * (1 - MAX_DAILY_LOSS)
                    or equity <= INITIAL_CASH * (1 - MAX_TOTAL_LOSS)
                    or trade_stats(self.trades, equity, self.peak_equity)["current_loss_streak"]
                    - self.loss_streak_baseline >= MAX_LOSS_STREAK):
                self.blocked = True
            action = "ESPERAR"
            reason = "Esperando la siguiente vela cerrada"
            score = 0
            agents = None
            if self.btc and (self.blocked or (self.stop is not None and price <= self.stop)):
                reason = "Límite diario" if self.blocked else "Stop: primer precio observado bajo el límite"
                self.fill("VENTA", price, timestamp, reason)
                action = "VENTA"
            if previous_seen is not None and latest > previous_seen:
                self.last_seen = latest
                update_outcomes(self.decisions, history)
                agents = opinions(history)
                score = sum(a["vote"] for a in agents)
                skipped = max(0, (latest - previous_seen) // 3_600_000 - 1)
                delay = f"; {skipped} vela(s) omitida(s) durante la desconexión" if skipped else ""
                # No usar una señal antigua para comprar tras una desconexión larga.
                stale = timestamp - (latest + 3_600_000) > 150_000
                if action != "VENTA" and self.btc and score <= -2:
                    if not stale:
                        self.fill("VENTA", price, timestamp, "Comité: dos votos de venta" + delay)
                        action, reason = "VENTA", "Cierre con precio observado al consultar Binance" + delay
                elif action != "VENTA" and not stale and not self.btc and not self.blocked and not self.paused and score >= 2:
                    budget = min(equity * MAX_EXPOSURE, self.cash / (1 + FEE))
                    if budget > 0:
                        self.fill("COMPRA", price, timestamp, "Comité: dos votos de compra" + delay, budget / price)
                        action, reason = "COMPRA", "Compra virtual con precio observado al consultar Binance" + delay
                elif action == "ESPERAR":
                    reason = ("Señal caducada; esperar próxima vela" if stale else
                              "Compras pausadas" if self.paused else
                              "Compras bloqueadas por límite diario" if self.blocked else
                              "Sin consenso suficiente") + delay
                agents += [
                    {"name": "Riesgo", "vote": 0,
                     "reason": f"Máx. 15 %; stop 2 %; bloqueo diario 3 %; {'BLOQUEADO' if self.blocked else 'permitido'}"},
                    {"name": "Director", "vote": 1 if score >= 2 else (-1 if score <= -2 else 0),
                     "reason": f"Votos {score:+d}; acción {action.lower()}"},
                ]
                record = {"time": timestamp, "signal_time": latest, "agents": agents,
                          "action": action, "reason": reason, "score": score,
                          "price": round(price, 2), "signal_close": history[-1]["close"],
                          "regime": regime(history), "stale": stale}
                self.decisions.append(record)
                self.decisions = self.decisions[-2000:]
                self.log("decision", record)
                self.status = "Nueva vela cerrada evaluada" + delay
            elif previous_seen is not None:
                self.status = "Conectado. Esperando una nueva vela cerrada."
                if action == "VENTA":
                    record = {"time": timestamp, "signal_time": latest,
                              "agents": [{"name": "Riesgo", "vote": 0, "reason": reason}],
                              "action": action, "reason": reason, "score": 0,
                              "price": round(price, 2), "signal_close": history[-1]["close"],
                              "regime": regime(history), "trigger": "risk"}
                    self.decisions.append(record)
                    self.decisions = self.decisions[-2000:]
                    self.log("decision", record)
                    self.status = "Venta virtual por límite de riesgo"

            equity = self.cash + self.btc * price
            self.peak_equity = max(self.peak_equity, equity)
            self.max_drawdown_pct = min(self.max_drawdown_pct,
                                        (equity / self.peak_equity - 1) * 100)
            if (equity <= self.day_start * (1 - MAX_DAILY_LOSS)
                    or equity <= INITIAL_CASH * (1 - MAX_TOTAL_LOSS)
                    or trade_stats(self.trades, equity, self.peak_equity)["current_loss_streak"]
                    - self.loss_streak_baseline >= MAX_LOSS_STREAK):
                self.blocked = True
            self.last_equity = equity
            self.equity_points.append({"time": timestamp, "equity": round(equity, 2)})
            self.equity_points = self.equity_points[-2000:]
            self.persist()
            return self.state()

    def state(self):
        with self.lock:
            price = self.last_price
            equity = self.cash + self.btc * price
            return {"mode": "live", "source": self.source, "symbol": "BTC/USDT", "interval": "1h",
                    "cursor": 0, "total": 0, "finished": False, "time": self.last_checked,
                    "price": round(price, 2), "cash": round(self.cash, 2),
                    "btc": round(self.btc, 8), "equity": round(equity, 2),
                    "pnl": round(equity - INITIAL_CASH, 2),
                    "drawdown_pct": round((equity / self.peak_equity - 1) * 100, 2),
                    "max_drawdown_pct": round(self.max_drawdown_pct, 2),
                    "market_regime": self.decisions[-1].get("regime") if self.decisions else None,
                    "analytics": trade_stats(self.trades, equity, self.peak_equity),
                    "agent_stats": agent_stats(self.decisions),
                    "exposure_pct": round(self.btc * price / equity * 100, 2) if equity else 0,
                    "stop": round(self.stop, 2) if self.stop else None,
                    "blocked": self.blocked, "paused": self.paused,
                    "status": self.status, "trades": self.trades[-25:],
                    "latest": self.decisions[-1] if self.decisions else None,
                    "recent": self.decisions[-10:][::-1], "chart": self.equity_points[-180:]}


def start_polling(sim):
    def run():
        while True:
            time.sleep(POLL_SECONDS)
            try:
                sim.poll_once()
            except Exception as exc:
                # Un error aislado no debe terminar el seguimiento sin aviso.
                with sim.lock:
                    sim.status = f"Error al guardar/actualizar: {exc}. Reintento automático."
    threading.Thread(target=run, name="paper-market-poll", daemon=True).start()
