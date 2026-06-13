"""新闻数据源 - 基于 akshare"""

import akshare as ak
import pandas as pd


def main() -> pd.DataFrame:
    """财经新闻头条(财新)"""
    return ak.stock_news_main_cx()


def economic(date: str = None, cookie: str = "") -> pd.DataFrame:
    """经济日历新闻(百度)
    Args:
        date: 日期 YYYYMMDD, 默认当天
        cookie: 百度 cookie (可选)
    """
    if date is None:
        from datetime import datetime
        date = datetime.now().strftime("%Y%m%d")
    return ak.news_economic_baidu(date=date, cookie=cookie)


def dividend_notify(date: str = None, cookie: str = "") -> pd.DataFrame:
    """分红配送通知(百度)"""
    if date is None:
        from datetime import datetime
        date = datetime.now().strftime("%Y%m%d")
    return ak.news_trade_notify_dividend_baidu(date=date, cookie=cookie)


def suspend_notify(date: str = None, cookie: str = "") -> pd.DataFrame:
    """停复牌通知(百度)"""
    if date is None:
        from datetime import datetime
        date = datetime.now().strftime("%Y%m%d")
    return ak.news_trade_notify_suspend_baidu(date=date, cookie=cookie)
