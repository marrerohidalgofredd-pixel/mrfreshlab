"""Velas horarias de Binance Spot para una reproducción histórica anterior."""
from __future__ import annotations

import json
import time
from datetime import date, datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

HOUR_MS = 3_600_000
DAY_MS = 24 * HOUR_MS
BASE = "https://data-api.binance.vision/api/v3/klines"


def _fetch_page(start_ms, end_ms):
    query = urlencode({"symbol": "BTCUSDT", "interval": "1h", "startTime": start_ms,
                       "endTime": end_ms, "limit": 1000})
    request = Request(BASE + "?" + query, headers={"User-Agent": "MrfreshTradingFloor/0.4"})
    try:
        with urlopen(request, timeout=15) as response:
            return json.load(response)
    except (HTTPError, URLError, TimeoutError, ValueError) as exc:
        raise RuntimeError(f"No se pudieron descargar las velas históricas: {exc}") from exc


def fetch_history(days=180, end_days_ago=30, *, end_date=None, fetch_page=None, now_ms=None):
    """Lee en páginas sin huecos; termina antes del periodo reciente ya explorado."""
    if not isinstance(days, int) or not 7 <= days <= 365:
        raise ValueError("--days debe estar entre 7 y 365")
    if not isinstance(end_days_ago, int) or not 1 <= end_days_ago <= 3650:
        raise ValueError("--end-days-ago debe estar entre 1 y 3650")
    current = int(time.time() * 1000) if now_ms is None else now_ms
    if end_date is not None:
        try:
            cutoff = date.fromisoformat(end_date)
        except ValueError as exc:
            raise ValueError("--end-date debe tener formato AAAA-MM-DD") from exc
        end_exclusive = int(datetime(cutoff.year, cutoff.month, cutoff.day,
                                     tzinfo=timezone.utc).timestamp() * 1000)
        if end_exclusive > current // HOUR_MS * HOUR_MS:
            raise ValueError("--end-date debe ser anterior al momento actual")
    else:
        end_exclusive = current // HOUR_MS * HOUR_MS - end_days_ago * DAY_MS
    start = end_exclusive - days * DAY_MS
    fetch = _fetch_page if fetch_page is None else fetch_page
    cursor = start
    candles = []
    while cursor < end_exclusive:
        rows = fetch(cursor, end_exclusive - 1)
        if not isinstance(rows, list) or not rows:
            raise RuntimeError(f"Faltan datos históricos desde {cursor}")
        for row in rows:
            try:
                candle = {"time": int(row[0]), "open": float(row[1]),
                          "high": float(row[2]), "low": float(row[3]),
                          "close": float(row[4]), "volume": float(row[5])}
                close_time = int(row[6])
            except (TypeError, ValueError, IndexError) as exc:
                raise RuntimeError("Binance devolvió una vela inválida") from exc
            if candle["time"] != cursor or close_time >= current or close_time >= end_exclusive:
                raise RuntimeError("Hay velas duplicadas, incompletas o un hueco en el histórico")
            if not (0 < candle["low"] <= min(candle["open"], candle["close"])
                    and candle["high"] >= max(candle["open"], candle["close"])
                    and candle["volume"] >= 0):
                raise RuntimeError("Binance devolvió precios o volumen inválidos")
            candles.append(candle)
            cursor += HOUR_MS
            if cursor >= end_exclusive:
                break
    if len(candles) != days * 24:
        raise RuntimeError("El histórico no cubre exactamente el periodo solicitado")
    return candles
