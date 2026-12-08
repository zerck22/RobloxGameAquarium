"""Seguimiento de tendencia, solo largos, velas de 4 h.

Reglas fijadas antes de mirar resultados (sin optimizar):
- Entrada: cierre por encima del máximo de los 20 días anteriores y por encima de la EMA de 200 velas.
- Salida: cierre por debajo del mínimo de los 10 días anteriores.
- Stop de emergencia: -20 % desde la entrada.
"""
from pandas import DataFrame
import talib.abstract as ta
from freqtrade.strategy import IStrategy


class TrendBreakout(IStrategy):
    INTERFACE_VERSION = 3
    timeframe = "4h"
    can_short = False
    process_only_new_candles = True
    startup_candle_count = 400

    minimal_roi = {"0": 100}      # sin objetivo de beneficio: sale por señal
    stoploss = -0.20
    use_exit_signal = True

    entry_bars = 120              # 20 días
    exit_bars = 60                # 10 días

    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        df["ema200"] = ta.EMA(df, timeperiod=200)
        df["hh"] = df["high"].rolling(self.entry_bars).max().shift(1)
        df["ll"] = df["low"].rolling(self.exit_bars).min().shift(1)
        return df

    def populate_entry_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[(df["close"] > df["hh"]) & (df["close"] > df["ema200"]) & (df["volume"] > 0), "enter_long"] = 1
        return df

    def populate_exit_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[(df["close"] < df["ll"]) & (df["volume"] > 0), "exit_long"] = 1
        return df
