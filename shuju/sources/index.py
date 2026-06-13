"""指数数据 - 基于 AKShare"""

import akshare as ak
import pandas as pd


# ═══════════════════════════════════════════════
# 一、A股指数 - 实时行情
# ═══════════════════════════════════════════════

def a_spot_em(symbol: str = "上证系列指数") -> pd.DataFrame:
    """A股指数实时行情(东财), symbol: 沪深重要指数/上证系列指数/深证系列指数/中证系列指数"""
    return ak.stock_zh_index_spot_em(symbol=symbol)


def a_spot_sina() -> pd.DataFrame:
    """A股指数实时行情(新浪)"""
    return ak.stock_zh_index_spot_sina()


# ═══════════════════════════════════════════════
# 二、A股指数 - 历史行情
# ═══════════════════════════════════════════════

def a_hist_sina(symbol: str) -> pd.DataFrame:
    """指数历史日线(新浪), symbol: sz399552"""
    return ak.stock_zh_index_daily(symbol=symbol)


def a_hist_tx(symbol: str, start: str = "", end: str = "") -> pd.DataFrame:
    """指数历史日线(腾讯), symbol: sh000001, start/end: YYYYMMDD"""
    return ak.stock_zh_index_daily_tx(symbol=symbol, start_date=start, end_date=end)


def a_hist_em(symbol: str, start: str = "19900101", end: str = "20500101") -> pd.DataFrame:
    """指数历史日线(东财), symbol: sz399552"""
    return ak.stock_zh_index_daily_em(symbol=symbol, start_date=start, end_date=end)


def a_hist(symbol: str, period: str = "daily",
           start: str = "19700101", end: str = "22220101") -> pd.DataFrame:
    """指数历史行情(东财通用), symbol: 000016, period: daily/weekly/monthly"""
    return ak.index_zh_a_hist(symbol=symbol, period=period,
                              start_date=start, end_date=end)


def a_hist_min(symbol: str, period: str = "5",
               start: str = "1979-09-01 09:32:00",
               end: str = "2222-01-01 09:32:00") -> pd.DataFrame:
    """指数分钟行情, symbol: 399006, period: 1/5/15/30/60"""
    return ak.index_zh_a_hist_min_em(symbol=symbol, period=period,
                                     start_date=start, end_date=end)


def a_hist_csindex(symbol: str) -> pd.DataFrame:
    """中证指数历史行情, symbol: 000300"""
    return ak.stock_zh_index_hist_csindex(symbol=symbol)


# ═══════════════════════════════════════════════
# 三、指数成分与信息
# ═══════════════════════════════════════════════

def cons(symbol: str) -> pd.DataFrame:
    """指数最新成分股, symbol: 000300"""
    return ak.index_stock_cons(symbol=symbol)


def cons_sina(symbol: str) -> pd.DataFrame:
    """指数成分股(新浪), symbol: 000300"""
    return ak.index_stock_cons_sina(symbol=symbol)


def cons_csindex(symbol: str) -> pd.DataFrame:
    """指数成分股(中证指数网), symbol: 000300"""
    return ak.index_stock_cons_csindex(symbol=symbol)


def cons_weight_csindex(symbol: str) -> pd.DataFrame:
    """指数成分权重(中证), symbol: 000300"""
    return ak.index_stock_cons_weight_csindex(symbol=symbol)


def info() -> pd.DataFrame:
    """指数信息一览表"""
    return ak.index_stock_info()


def value_csindex(symbol: str) -> pd.DataFrame:
    """中证指数估值数据"""
    return ak.stock_zh_index_value_csindex(symbol=symbol)


# ═══════════════════════════════════════════════
# 四、港股指数
# ═══════════════════════════════════════════════

def hk_spot_sina() -> pd.DataFrame:
    """港股指数实时(新浪)"""
    return ak.stock_hk_index_spot_sina()


def hk_spot_em() -> pd.DataFrame:
    """港股指数实时(东财)"""
    return ak.stock_hk_index_spot_em()


def hk_hist_sina(symbol: str) -> pd.DataFrame:
    """港股指数历史(新浪), symbol: CES100"""
    return ak.stock_hk_index_daily_sina(symbol=symbol)


def hk_hist_em(symbol: str) -> pd.DataFrame:
    """港股指数历史(东财), symbol: HSTECF2L"""
    return ak.stock_hk_index_daily_em(symbol=symbol)


# ═══════════════════════════════════════════════
# 五、美股指数
# ═══════════════════════════════════════════════

def us_hist(symbol: str = ".INX") -> pd.DataFrame:
    """美股指数历史, symbol: .INX/.IXIC/.DJI/.NDX"""
    return ak.index_us_stock_sina(symbol=symbol)


# ═══════════════════════════════════════════════
# 六、全球指数
# ═══════════════════════════════════════════════

def global_spot() -> pd.DataFrame:
    """全球指数实时行情(东财)"""
    return ak.index_global_spot_em()


def global_hist_em(symbol: str) -> pd.DataFrame:
    """全球指数历史(东财), symbol: 美元指数"""
    return ak.index_global_hist_em(symbol=symbol)


def global_hist_sina(symbol: str) -> pd.DataFrame:
    """全球指数历史(新浪), symbol: 瑞士股票指数"""
    return ak.index_global_hist_sina(symbol=symbol)


def global_name_table() -> pd.DataFrame:
    """全球指数名称对照表"""
    return ak.index_global_name_table()
