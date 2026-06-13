"""宏观经济数据源 - 基于 akshare"""

import akshare as ak
import pandas as pd


def gdp() -> pd.DataFrame:
    """中国GDP数据"""
    return ak.macro_china_gdp()


def cpi() -> pd.DataFrame:
    """CPI 居民消费价格指数"""
    return ak.macro_china_cpi_monthly()


def pmi() -> pd.DataFrame:
    """PMI 采购经理人指数"""
    return ak.macro_china_pmi()


def interest_rate() -> pd.DataFrame:
    """LPR 贷款利率"""
    return ak.macro_china_lpr()


def money_supply() -> pd.DataFrame:
    """M0/M1/M2 货币供应量"""
    return ak.macro_china_money_supply()


def foreign_reserve() -> pd.DataFrame:
    """外汇储备"""
    return ak.macro_china_fx_reserves_yearly()


def shibor() -> pd.DataFrame:
    """Shibor 拆借利率"""
    return ak.macro_china_shibor_all()


def social_financing() -> pd.DataFrame:
    """社会融资规模"""
    return ak.macro_china_new_financial_credit()


def industrial_production() -> pd.DataFrame:
    """工业增加值"""
    return ak.macro_china_industrial_production_yoy()


def retail_sales() -> pd.DataFrame:
    """社会消费品零售总额"""
    return ak.macro_china_consumer_goods_retail()


def cci() -> pd.DataFrame:
    """消费者信心指数"""
    if hasattr(ak, 'macro_china_cci'):
        return ak.macro_china_cci()
    # fallback: 商品指数
    return ak.index_cci_cx()


def fx_spot() -> pd.DataFrame:
    """人民币即期汇率(CNY/USD)"""
    return ak.fx_spot_quote()
