"""Métricas descriptivas y evaluación posterior de señales; nunca decide órdenes."""
from __future__ import annotations

from app import INITIAL_CASH, ema

HORIZONS = (1, 3, 5)


def regime(history):
    if len(history) < 50:
        return "UNCERTAIN"
    closes = [bar["close"] for bar in history]
    changes = [b / a - 1 for a, b in zip(closes[-21:-1], closes[-20:])]
    volatility = (sum(x * x for x in changes) / len(changes)) ** .5
    if volatility > .018:
        return "HIGH_VOLATILITY"
    if volatility < .001:
        return "LOW_VOLATILITY"
    fast, slow = ema(closes, 20), ema(closes, 50)
    if fast > slow * 1.005:
        return "TRENDING_UP"
    if fast < slow * .995:
        return "TRENDING_DOWN"
    return "RANGING"


def update_outcomes(decisions, closed_candles):
    """Evalúa el precio de cierre 1/3/5 velas DESPUÉS de la señal."""
    by_time = {c["time"]: i for i, c in enumerate(closed_candles)}
    for decision in decisions:
        index = by_time.get(decision["signal_time"])
        if index is None:
            continue  # historial insuficiente: nunca inventar resultado
        outcomes = decision.setdefault("outcomes", {})
        for horizon in HORIZONS:
            key = str(horizon)
            if key not in outcomes and index + horizon < len(closed_candles):
                start = closed_candles[index]["close"]
                end = closed_candles[index + horizon]["close"]
                outcomes[key] = {"return_pct": round((end / start - 1) * 100, 5),
                                 "close_time": closed_candles[index + horizon]["time"]}


def agent_stats(decisions):
    stats = {}
    for decision in decisions:
        for agent in decision["agents"]:
            if agent["name"] in ("Riesgo", "Director") or not agent["vote"]:
                continue
            row = stats.setdefault(agent["name"], {str(h): {"signals": 0, "correct": 0} for h in HORIZONS})
            for horizon, outcome in decision.get("outcomes", {}).items():
                if horizon not in row or outcome["return_pct"] == 0:
                    continue  # empate: sin acierto ni error
                row[horizon]["signals"] += 1
                row[horizon]["correct"] += int(agent["vote"] * outcome["return_pct"] > 0)
    for row in stats.values():
        for result in row.values():
            result["accuracy_pct"] = (round(result["correct"] / result["signals"] * 100, 1)
                                      if result["signals"] else None)
    return stats


def trade_stats(trades, equity, peak):
    closed = []
    opened = None
    for trade in trades:
        if trade["side"] == "COMPRA":
            opened = trade
        elif opened is not None:
            qty = opened["btc"]
            # Los valores antiguos se guardaban redondeados a 8 decimales/2 decimales.
            closed.append(trade["btc"] * trade["price"] - trade["fee_usdt"]
                          - qty * opened["price"] - opened["fee_usdt"])
            opened = None
    wins = [x for x in closed if x > 0]
    losses = [x for x in closed if x < 0]
    best_win = best_loss = win_run = loss_run = 0
    for pnl in closed:
        win_run = win_run + 1 if pnl > 0 else 0
        loss_run = loss_run + 1 if pnl < 0 else 0
        best_win, best_loss = max(best_win, win_run), max(best_loss, loss_run)
    return {"round_trips": len(closed), "wins": len(wins), "losses": len(losses),
            "win_rate_pct": round(len(wins) / len(closed) * 100, 2) if closed else None,
            "profit_factor": round(sum(wins) / -sum(losses), 3) if losses else None,
            "expectancy_usdt": round(sum(closed) / len(closed), 2) if closed else None,
            "best_win_streak": best_win, "best_loss_streak": best_loss,
            "current_loss_streak": loss_run, "fees_usdt": round(sum(x["fee_usdt"] for x in trades), 2),
            "return_pct": round((equity / INITIAL_CASH - 1) * 100, 2),
            "equity_peak": round(peak, 2)}
