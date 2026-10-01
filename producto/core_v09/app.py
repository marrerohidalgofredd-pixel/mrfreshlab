#!/usr/bin/env python3
"""Mrfresh Trading Floor: simulador educativo de contado, sin órdenes reales."""
from __future__ import annotations

from contextlib import closing
import argparse
import csv
import io
import json
import math
import random
import sqlite3
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
INITIAL_CASH = 10_000.0  # USDT; no son euros
FEE = 0.001  # hipótesis: 0,10 % por lado, configurable en el código
MAX_EXPOSURE = 0.15
STOP_PCT = 0.02
MAX_DAILY_LOSS = 0.03
MAX_TOTAL_LOSS = 0.08
MAX_LOSS_STREAK = 3
WARMUP = 60


def demo_candles(count=360):
    """Serie sintética determinista. No representa precios reales ni resultados esperados."""
    rng = random.Random(42)
    start = 1_700_000_000_000
    price = 40_000.0
    out = []
    for i in range(count):
        change = rng.gauss(0, 0.004) + 0.0003 * math.sin(i / 27)
        opening = price
        closing = max(100.0, opening * (1 + change))
        spread = abs(rng.gauss(0.002, 0.0008))
        high = max(opening, closing) * (1 + spread)
        low = min(opening, closing) * (1 - spread)
        out.append({"time": start + i * 3_600_000, "open": opening,
                    "high": high, "low": low, "close": closing,
                    "volume": max(1.0, rng.gauss(100, 25))})
        price = closing
    return out


def binance_candles():
    # API pública de Spot; no emplea claves ni endpoints de órdenes.
    query = urlencode({"symbol": "BTCUSDT", "interval": "1h", "limit": 500})
    url = "https://data-api.binance.vision/api/v3/klines?" + query
    req = Request(url, headers={"User-Agent": "MrfreshTradingFloor/0.3"})
    try:
        with urlopen(req, timeout=12) as response:
            rows = json.load(response)
    except (HTTPError, URLError, TimeoutError, ValueError) as exc:
        raise RuntimeError(f"No se pudieron descargar las velas públicas: {exc}") from exc
    if not isinstance(rows, list):
        raise RuntimeError(f"Respuesta inesperada de Binance: {str(rows)[:150]}")
    now_ms = int(time.time() * 1000)
    candles = []
    for row in rows:
        if int(row[6]) >= now_ms:  # nunca usar una vela aún abierta
            continue
        candle = {"time": int(row[0]), "open": float(row[1]),
                  "high": float(row[2]), "low": float(row[3]),
                  "close": float(row[4]), "volume": float(row[5])}
        if not (candle["low"] > 0 and candle["low"] <= min(candle["open"], candle["close"])
                and candle["high"] >= max(candle["open"], candle["close"])):
            raise RuntimeError("Binance devolvió una vela inválida")
        candles.append(candle)
    if len(candles) < WARMUP + 2:
        raise RuntimeError("No hay suficientes velas cerradas")
    return candles


def ema(values, period):
    result = values[0]
    weight = 2 / (period + 1)
    for value in values[1:]:
        result += (value - result) * weight
    return result


def rsi(closes, period=14):
    moves = [b - a for a, b in zip(closes[-period-1:-1], closes[-period:])]
    gains = sum(max(0, move) for move in moves)
    losses = sum(max(0, -move) for move in moves)
    if losses == 0:
        return 100.0 if gains else 50.0
    return 100 - 100 / (1 + gains / losses)


def opinions(history):
    closes = [c["close"] for c in history]
    fast, slow = ema(closes, 20), ema(closes, 50)
    strength = rsi(closes)
    tech = 1 if 45 <= strength <= 65 and closes[-1] > fast else (-1 if strength > 72 or closes[-1] < fast * .992 else 0)
    trend = 1 if fast > slow * 1.002 else (-1 if fast < slow * .998 else 0)
    momentum = closes[-1] / closes[-5] - 1
    volume_ratio = history[-1]["volume"] / max(1e-9, sum(c["volume"] for c in history[-21:-1]) / 20)
    flow = 1 if momentum > .004 and volume_ratio > .9 else (-1 if momentum < -.004 else 0)
    return [
        {"name": "Técnico", "vote": tech, "reason": f"RSI {strength:.1f}; precio {'sobre' if closes[-1] > fast else 'bajo'} EMA20"},
        {"name": "Tendencia", "vote": trend, "reason": f"EMA20 {fast:,.0f} / EMA50 {slow:,.0f}"},
        {"name": "Volumen", "vote": flow, "reason": f"Impulso 4h {momentum:+.2%}; volumen relativo {volume_ratio:.2f}x"},
    ]


class Simulation:
    fee_rate = FEE
    slippage_rate = 0.0

    def __init__(self, candles, source, db_path=None, *, consensus=2,
                 fee_rate=FEE, slippage_rate=0.0):
        if consensus not in (2, 3):
            raise ValueError("El umbral de consenso debe ser 2 o 3")
        if not (0 <= fee_rate < 0.1 and 0 <= slippage_rate < 0.1):
            raise ValueError("Comisión y deslizamiento deben estar entre 0 % y 10 %")
        self.candles = candles
        self.source = source
        self.db_path = db_path
        self.consensus = consensus
        self.fee_rate = fee_rate
        self.slippage_rate = slippage_rate
        self.lock = threading.RLock()
        self.reset()

    def reset(self):
        with self.lock:
            self.cursor = WARMUP
            self.cash = INITIAL_CASH
            self.btc = 0.0
            self.stop = None
            self.entry = None
            self.day = None
            self.day_start = INITIAL_CASH
            self.blocked = False
            self.trades = []
            self.decisions = []
            self.equity_points = []
            self.max_drawdown_pct = 0.0
            self.peak_equity = INITIAL_CASH
            self.last_equity = INITIAL_CASH
            self.loss_streak_baseline = 0
            if self.db_path:
                with closing(sqlite3.connect(self.db_path)) as conn, conn:
                    conn.execute("CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, session TEXT, kind TEXT, payload TEXT)")
                self.session = datetime.now(timezone.utc).isoformat()

    def log(self, kind, payload):
        if self.db_path:
            with closing(sqlite3.connect(self.db_path)) as conn, conn:
                conn.execute("INSERT INTO events(session,kind,payload) VALUES(?,?,?)",
                             (self.session, kind, json.dumps(payload, ensure_ascii=False)))

    def fill(self, side, price, timestamp, reason, quantity=None):
        # Escenario conservador: compras más caras y ventas más baratas.
        # El stop intravela usa este mismo ajuste después de tocar el nivel.
        price *= 1 + self.slippage_rate if side == "COMPRA" else 1 - self.slippage_rate
        if side == "COMPRA":
            assert quantity is not None and quantity > 0
            self.cash -= quantity * price * (1 + self.fee_rate)
            self.btc += quantity
            self.entry = price
            self.stop = price * (1 - STOP_PCT)
        else:
            quantity = self.btc
            self.cash += quantity * price * (1 - self.fee_rate)
            self.btc = 0.0
            self.entry = None
            self.stop = None
        row = {"time": timestamp, "side": side, "price": round(price, 2),
               "btc": round(quantity, 8), "fee_usdt": round(quantity * price * self.fee_rate, 2), "reason": reason}
        self.trades.append(row)
        self.log("trade", row)

    def step(self, *, emit_state=True):
        with self.lock:
            if self.cursor >= len(self.candles):
                return self.state() if emit_state else None
            # Al decidir, solo son visibles las velas anteriores. La orden simulada
            # se ejecuta a la apertura de la siguiente vela, nunca al cierre conocido.
            history = self.candles[:self.cursor]
            current = self.candles[self.cursor]
            price = current["open"]
            timestamp = current["time"]
            date = datetime.fromtimestamp(timestamp / 1000, timezone.utc).date().isoformat()
            if date != self.day:
                self.day = date
                # Referencia del día: última observación, antes del salto nocturno.
                self.day_start = self.last_equity
                self.blocked = False
                from analytics import trade_stats
                self.loss_streak_baseline = trade_stats(self.trades, self.last_equity, self.peak_equity)["current_loss_streak"]
            agents = opinions(history)
            score = sum(a["vote"] for a in agents)
            action = "ESPERAR"
            reason = "Sin consenso suficiente"

            equity_at_open = self.cash + self.btc * price
            from analytics import agent_stats, regime, trade_stats, update_outcomes
            if (equity_at_open <= self.day_start * (1 - MAX_DAILY_LOSS)
                    or equity_at_open <= INITIAL_CASH * (1 - MAX_TOTAL_LOSS)
                    or trade_stats(self.trades, equity_at_open, self.peak_equity)["current_loss_streak"]
                    - self.loss_streak_baseline >= MAX_LOSS_STREAK):
                self.blocked = True
            if self.blocked:
                reason = "Pérdida diaria máxima alcanzada; compras bloqueadas hasta el próximo día UTC"
                if self.btc:
                    self.fill("VENTA", price, timestamp, "Corte diario")
                    action = "VENTA"
            elif self.btc and self.stop is not None and price <= self.stop:
                self.fill("VENTA", price, timestamp, "Stop: apertura por debajo del límite")
                action, reason = "VENTA", "Stop ejecutado en apertura con salto de precio"
            elif self.btc and score <= -self.consensus:
                self.fill("VENTA", price, timestamp, f"Comité: al menos {self.consensus} votos de venta")
                action, reason = "VENTA", "El comité recomienda cerrar la posición spot"
            elif not self.btc and score >= self.consensus:
                # Exposición <=15 % del patrimonio; stop a 2 % equivale a riesgo
                # nominal <=0,3 % del patrimonio antes de deslizamiento y comisiones.
                budget = min(equity_at_open * MAX_EXPOSURE, self.cash / (1 + self.fee_rate))
                qty = budget / (price * (1 + self.slippage_rate))
                if qty > 0:
                    self.fill("COMPRA", price, timestamp, f"Comité: al menos {self.consensus} votos de compra", qty)
                    action, reason = "COMPRA", "Consenso de compra; límite de exposición 15 %"

            # Tras una compra en apertura, el mínimo de la vela siguiente puede
            # tocar el stop. Un salto se resuelve a la apertura (arriba).
            if self.btc and self.stop is not None and current["low"] <= self.stop:
                stop_price = self.stop
                self.fill("VENTA", stop_price, timestamp, "Stop intravela simulado")
                action, reason = "VENTA", "Stop intravela; trayectoria real desconocida"

            end_equity = self.cash + self.btc * current["close"]
            self.peak_equity = max(self.peak_equity, end_equity)
            self.max_drawdown_pct = min(self.max_drawdown_pct,
                                        (end_equity / self.peak_equity - 1) * 100)
            if end_equity <= self.day_start * (1 - MAX_DAILY_LOSS):
                self.blocked = True
                # El bloqueo ocurre después de conocer el cierre: el siguiente
                # paso liquida al precio de apertura siguiente, no retroactivamente.
                reason += "; bloqueo activado para la siguiente vela"
            if end_equity <= INITIAL_CASH * (1 - MAX_TOTAL_LOSS):
                self.blocked = True
            if (trade_stats(self.trades, end_equity, self.peak_equity)["current_loss_streak"]
                    - self.loss_streak_baseline >= MAX_LOSS_STREAK):
                self.blocked = True
            self.last_equity = end_equity
            risk = {"name": "Riesgo", "vote": 0,
                    "reason": f"Exposición máx. 15 %; stop 2 %; pérdida diaria máx. 3 %; {'BLOQUEADO' if self.blocked else 'permitido'}"}
            director = {"name": "Director", "vote": 1 if score >= self.consensus else (-1 if score <= -self.consensus else 0),
                        "reason": f"Suma de votos {score:+d}; acción {action.lower()}"}
            record = {"time": timestamp, "signal_time": history[-1]["time"],
                      "agents": agents + [risk, director], "action": action,
                      "reason": reason, "score": score, "price": round(price, 2),
                      "signal_close": history[-1]["close"], "regime": regime(history)}
            self.decisions.append(record)
            # Solo las seis señales recientes pueden adquirir un nuevo resultado
            # a 1, 3 o 5 velas. Evita volver a recorrer miles de decisiones.
            update_outcomes(self.decisions[-6:], self.candles[max(0, self.cursor-6):self.cursor+1])
            self.equity_points.append({"time": timestamp, "equity": round(end_equity, 2)})
            self.log("decision", record)
            self.cursor += 1
            return self.state() if emit_state else None

    def run_all(self):
        """Reproduce todo el tramo sin esperar ni recalcular la interfaz por vela."""
        with self.lock:
            while self.cursor < len(self.candles):
                self.step(emit_state=False)
            return self.state()

    def state(self):
        with self.lock:
            from analytics import agent_stats, trade_stats
            shown = self.candles[min(self.cursor - 1, len(self.candles) - 1)]
            price = shown["close"]
            equity = self.cash + self.btc * price
            peak = self.peak_equity
            return {"source": self.source, "symbol": "BTC/USDT", "interval": "1h",
                    "mode": "replay",
                    "cursor": self.cursor - WARMUP, "total": len(self.candles) - WARMUP,
                    "finished": self.cursor >= len(self.candles),
                    "price": round(price, 2), "time": shown["time"],
                    "cash": round(self.cash, 2), "btc": round(self.btc, 8),
                    "equity": round(equity, 2), "pnl": round(equity - INITIAL_CASH, 2),
                    "drawdown_pct": round((equity / peak - 1) * 100, 2),
                    "max_drawdown_pct": round(self.max_drawdown_pct, 2),
                    "market_regime": self.decisions[-1].get("regime") if self.decisions else None,
                    "analytics": trade_stats(self.trades, equity, peak),
                    "agent_stats": agent_stats(self.decisions),
                    "exposure_pct": round(self.btc * price / equity * 100, 2) if equity else 0,
                    "stop": round(self.stop, 2) if self.stop else None,
                    "blocked": self.blocked, "trades": self.trades[-25:],
                    "latest": self.decisions[-1] if self.decisions else None,
                    "recent": self.decisions[-10:][::-1],
                    "chart": self.equity_points[-180:]}

    def csv_bytes(self):
        with self.lock:
            buf = io.StringIO()
            writer = csv.DictWriter(buf, fieldnames=["time", "side", "price", "btc", "fee_usdt", "reason"])
            writer.writeheader()
            writer.writerows(self.trades)
            return buf.getvalue().encode("utf-8-sig")


def make_handler(sim):
    class Handler(BaseHTTPRequestHandler):
        def respond(self, status, body, content_type="application/json; charset=utf-8"):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                self.respond(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/departamentos":
                from oficina_departamentos import dashboard, read_state
                self.respond(200, dashboard(read_state()).encode("utf-8"), "text/html; charset=utf-8")
            elif self.path.startswith("/informes_departamentos/"):
                from oficina_departamentos import ROLES
                name = self.path.removeprefix("/informes_departamentos/")
                if name in {f"{role}.html" for role in ROLES} | {"technical_ficha.html"}:
                    report = HERE / "informes_departamentos" / name
                    if report.is_file():
                        self.respond(200, report.read_bytes(), "text/html; charset=utf-8")
                        return
                self.respond(404, b'{"error":"Informe no disponible"}')
            elif self.path == "/api/state":
                self.respond(200, json.dumps(sim.state(), ensure_ascii=False).encode())
            elif self.path == "/api/trades.csv":
                self.respond(200, sim.csv_bytes(), "text/csv; charset=utf-8")
            else:
                self.respond(404, b'{"error":"No encontrado"}')

        def do_POST(self):
            allowed_origins = (None, f"http://127.0.0.1:{self.server.server_port}",
                               f"http://localhost:{self.server.server_port}")
            if self.headers.get("Origin") not in allowed_origins:
                self.respond(403, b'{"error":"Origen no permitido"}')
                return
            if self.path == "/api/step":
                if getattr(sim, "live", False):
                    self.respond(409, '{"error":"El seguimiento avanza automáticamente"}'.encode())
                    return
                state = sim.step()
            elif self.path == "/api/run":
                if getattr(sim, "live", False):
                    self.respond(409, '{"error":"El seguimiento no se puede adelantar"}'.encode())
                    return
                state = sim.run_all()
            elif self.path == "/api/reset":
                if getattr(sim, "live", False):
                    self.respond(409, '{"error":"El seguimiento conserva la sesión"}'.encode())
                    return
                sim.reset()
                state = sim.state()
            elif self.path == "/api/pause" and getattr(sim, "live", False):
                state = sim.toggle_pause()
            else:
                self.respond(404, b'{"error":"No encontrado"}')
                return
            self.respond(200, json.dumps(state, ensure_ascii=False).encode())

    return Handler


def main():
    parser = argparse.ArgumentParser(description="Trading Floor educativo: exclusivamente simulación")
    parser.add_argument("--source", choices=["demo", "binance", "backtest", "live"], default="demo",
                        help="demo: sintético; binance: histórico reciente; backtest: histórico largo; live: virtual")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--days", type=int, default=180, help="días de backtest (7–365)")
    parser.add_argument("--end-days-ago", type=int, default=30,
                        help="el backtest termina esta cantidad de días antes de hoy")
    parser.add_argument("--end-date", help="límite exclusivo UTC en AAAA-MM-DD para repetir el mismo tramo")
    args = parser.parse_args()
    if args.source == "live":
        from live import LiveSimulation, start_polling
        sim = LiveSimulation(HERE / "seguimiento_virtual.sqlite3")
        start_polling(sim)
    else:
        if args.source == "backtest":
            from history import fetch_history
            candles = fetch_history(args.days, args.end_days_ago, end_date=args.end_date)
            source = f"BINANCE · {args.days} DÍAS ANTERIORES"
            sim = Simulation(candles, source)  # memoria, exportable como CSV
        else:
            candles = demo_candles() if args.source == "demo" else binance_candles()
            sim = Simulation(candles, "DEMO · DATOS SINTÉTICOS" if args.source == "demo"
                             else "BINANCE · HISTÓRICO PÚBLICO", HERE / "historial.sqlite3")
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(sim))
    print(f"Abre http://127.0.0.1:{args.port} en este ordenador (Ctrl+C para detener)")
    print(f"Fuente: {sim.source}. Operaciones simuladas; capital inicial {INITIAL_CASH:,.0f} USDT.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nHasta pronto")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

