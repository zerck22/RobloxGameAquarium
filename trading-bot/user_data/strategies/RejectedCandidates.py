from pandas import DataFrame
import talib.abstract as ta
from freqtrade.strategy import IStrategy


class DipInUptrend(IStrategy):
    """Reversión a la media, 4 h: compra caídas bruscas (z < -2) dentro de tendencia alcista; sale al volver a la media."""
    INTERFACE_VERSION = 3
    timeframe = "4h"
    can_short = False
    process_only_new_candles = True
    startup_candle_count = 400
    minimal_roi = {"0": 100}
    stoploss = -0.10
    use_exit_signal = True

    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        df["ema200"] = ta.EMA(df, timeperiod=200)
        df["sma20"] = df["close"].rolling(20).mean()
        df["z"] = (df["close"] - df["sma20"]) / df["close"].rolling(20).std()
        return df

    def populate_entry_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[(df["z"] < -2) & (df["close"] > df["ema200"]) & (df["volume"] > 0), "enter_long"] = 1
        return df

    def populate_exit_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[(df["close"] > df["sma20"]) & (df["volume"] > 0), "exit_long"] = 1
        return df


class DailyTrend(IStrategy):
    """Tendencia lenta, velas diarias: dentro si el cierre supera la media de 100 días, fuera si cae por debajo."""
    INTERFACE_VERSION = 3
    timeframe = "1d"
    can_short = False
    process_only_new_candles = True
    startup_candle_count = 120
    minimal_roi = {"0": 100}
    stoploss = -0.25
    use_exit_signal = True

    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        df["sma100"] = df["close"].rolling(100).mean()
        return df

    def populate_entry_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[(df["close"] > df["sma100"]) & (df["volume"] > 0), "enter_long"] = 1
        return df

    def populate_exit_trend(self, df: DataFrame, metadata: dict) -> DataFrame:
        df.loc[(df["close"] < df["sma100"]) & (df["volume"] > 0), "exit_long"] = 1
        return df
