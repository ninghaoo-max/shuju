"""Tushare Pro 数据源"""

import tushare as ts
import pandas as pd
from ..utils.output import console

_pro = None


def init(token=None):
    global _pro
    if token:
        _pro = ts.pro_api(token)
    else:
        from ..config import load_config
        cfg = load_config()
        t_token = cfg.get("tushare", {}).get("token")
        if t_token:
            _pro = ts.pro_api(t_token)
        else:
            _pro = ts.pro_api()
    return _pro


def get_pro():
    global _pro
    if _pro is None:
        init()
    return _pro


def _call(api_name, **kwargs):
    """统一调用 Tushare API"""
    try:
        pro = get_pro()
        if pro is None:
            console.print("[red]Tushare Pro 未初始化/无 token[/]")
            return None
        return pro.query(api_name, **kwargs)
    except Exception as e:
        err_msg = str(e).strip()
        if "api init error" in err_msg or "token" in err_msg.lower():
            # ts.pro_api() already printed the real error to stdout
            return None
        console.print(f"[red]Tushare {api_name} 调用失败: {err_msg}[/]")
        return None


# ═══════════════════════════════════════════════
# 一、基础数据
# ═══════════════════════════════════════════════

def stock_basic(ts_code=None, list_status="L", exchange="") -> pd.DataFrame:
    """股票基础信息列表, list_status: L上市/D退市/P暂停, exchange: SSE/SZSE/BSE"""
    return _call("stock_basic", ts_code=ts_code,
                 list_status=list_status, exchange=exchange)


def trade_cal(exchange="SSE", start_date="20250101", end_date="20261231") -> pd.DataFrame:
    """交易日历, exchange: SSE/SZSE"""
    return _call("trade_cal", exchange=exchange,
                 start_date=start_date, end_date=end_date)


def namechange(ts_code, start_date="", end_date="") -> pd.DataFrame:
    """股票曾用名"""
    return _call("namechange", ts_code=ts_code,
                 start_date=start_date, end_date=end_date)


def hs_const(hs_type="SH") -> pd.DataFrame:
    """沪深股通成份股, hs_type: SH沪股通/SZ深股通"""
    return _call("hs_const", hs_type=hs_type)


def stock_company(ts_code=None, exchange="") -> pd.DataFrame:
    """上市公司基本信息"""
    return _call("stock_company", ts_code=ts_code, exchange=exchange)


# ═══════════════════════════════════════════════
# 二、行情数据
# ═══════════════════════════════════════════════

def daily(ts_code, start_date="", end_date="", adj="") -> pd.DataFrame:
    """日线行情, adj: qfq前复权/hfq后复权/空不复权"""
    return _call("daily", ts_code=ts_code,
                 start_date=start_date, end_date=end_date, adj=adj)


def weekly(ts_code, start_date="", end_date="", adj="") -> pd.DataFrame:
    """周线行情"""
    return _call("weekly", ts_code=ts_code,
                 start_date=start_date, end_date=end_date, adj=adj)


def monthly(ts_code, start_date="", end_date="", adj="") -> pd.DataFrame:
    """月线行情"""
    return _call("monthly", ts_code=ts_code,
                 start_date=start_date, end_date=end_date, adj=adj)


def daily_basic(ts_code="", trade_date="", start_date="", end_date="") -> pd.DataFrame:
    """每日指标(换手率/量比/市盈率等)"""
    return _call("daily_basic", ts_code=ts_code, trade_date=trade_date,
                 start_date=start_date, end_date=end_date)


def adj_factor(ts_code="", trade_date="") -> pd.DataFrame:
    """复权因子"""
    return _call("adj_factor", ts_code=ts_code, trade_date=trade_date)


def suspend_d(ts_code="", suspend_type="", trade_date="") -> pd.DataFrame:
    """停复牌信息"""
    return _call("suspend_d", ts_code=ts_code,
                 suspend_type=suspend_type, trade_date=trade_date)


# ═══════════════════════════════════════════════
# 三、指数
# ═══════════════════════════════════════════════

def index_basic(market="SSE") -> pd.DataFrame:
    """指数基本信息, market: SSE/SZSE"""
    return _call("index_basic", market=market)


def index_daily(ts_code, start_date="", end_date="") -> pd.DataFrame:
    """指数日线行情"""
    return _call("index_daily", ts_code=ts_code,
                 start_date=start_date, end_date=end_date)


def index_weight(index_code, trade_date="") -> pd.DataFrame:
    """指数成分和权重"""
    return _call("index_weight", index_code=index_code,
                 trade_date=trade_date)


# ═══════════════════════════════════════════════
# 四、财务数据
# ═══════════════════════════════════════════════

def income(ts_code, start_date="", end_date="", period="") -> pd.DataFrame:
    """利润表"""
    return _call("income", ts_code=ts_code,
                 start_date=start_date, end_date=end_date, period=period)


def balancesheet(ts_code, start_date="", end_date="", period="") -> pd.DataFrame:
    """资产负债表"""
    return _call("balancesheet", ts_code=ts_code,
                 start_date=start_date, end_date=end_date, period=period)


def cashflow(ts_code, start_date="", end_date="", period="") -> pd.DataFrame:
    """现金流量表"""
    return _call("cashflow", ts_code=ts_code,
                 start_date=start_date, end_date=end_date, period=period)


def forecast(ts_code="", start_date="", end_date="") -> pd.DataFrame:
    """业绩预告"""
    return _call("forecast", ts_code=ts_code,
                 start_date=start_date, end_date=end_date)


def express(ts_code="", start_date="", end_date="") -> pd.DataFrame:
    """业绩快报"""
    return _call("express", ts_code=ts_code,
                 start_date=start_date, end_date=end_date)


def dividend(ts_code="", start_date="", end_date="") -> pd.DataFrame:
    """分红送股"""
    return _call("dividend", ts_code=ts_code,
                 start_date=start_date, end_date=end_date)


def fina_indicator(ts_code="", start_date="", end_date="", period="") -> pd.DataFrame:
    """财务指标数据"""
    return _call("fina_indicator", ts_code=ts_code,
                 start_date=start_date, end_date=end_date, period=period)


def fina_mainbz(ts_code, start_date="", end_date="", type_code="") -> pd.DataFrame:
    """主营业务构成, type_code: P按产品/D按地区/I按行业"""
    return _call("fina_mainbz", ts_code=ts_code,
                 start_date=start_date, end_date=end_date, type_code=type_code)


# ═══════════════════════════════════════════════
# 五、市场参考
# ═══════════════════════════════════════════════

def margin(trade_date="", start_date="", end_date="") -> pd.DataFrame:
    """融资融券交易汇总"""
    return _call("margin", trade_date=trade_date,
                 start_date=start_date, end_date=end_date)


def margin_detail(trade_date="", start_date="", end_date="") -> pd.DataFrame:
    """融资融券交易明细"""
    return _call("margin_detail", trade_date=trade_date,
                 start_date=start_date, end_date=end_date)


def top10_holders(ts_code, start_date="", end_date="") -> pd.DataFrame:
    """前十大股东"""
    return _call("top10_holders", ts_code=ts_code,
                 start_date=start_date, end_date=end_date)


def top10_floatholders(ts_code, start_date="", end_date="") -> pd.DataFrame:
    """前十大流通股东"""
    return _call("top10_floatholders", ts_code=ts_code,
                 start_date=start_date, end_date=end_date)


def stk_holdernumber(ts_code, start_date="", end_date="") -> pd.DataFrame:
    """股东人数"""
    return _call("stk_holdernumber", ts_code=ts_code,
                 start_date=start_date, end_date=end_date)


def repurchase(start_date="", end_date="") -> pd.DataFrame:
    """股票回购"""
    return _call("repurchase", start_date=start_date, end_date=end_date)


def concept() -> pd.DataFrame:
    """概念股分类"""
    return _call("concept")


def concept_detail(concept_code="", ts_code="") -> pd.DataFrame:
    """概念股明细(分类成分股)"""
    kwargs = {}
    if concept_code:
        kwargs["concept_code"] = concept_code
    if ts_code:
        kwargs["ts_code"] = ts_code
    return _call("concept_detail", **kwargs)


def block_trade(trade_date="", start_date="", end_date="") -> pd.DataFrame:
    """大宗交易"""
    return _call("block_trade", trade_date=trade_date,
                 start_date=start_date, end_date=end_date)


def stk_account(start_date="", end_date="") -> pd.DataFrame:
    """股票开户数据"""
    return _call("stk_account", start_date=start_date, end_date=end_date)


def stk_mkt(trade_date="", start_date="", end_date="") -> pd.DataFrame:
    """市场交易统计"""
    return _call("stk_mkt", trade_date=trade_date,
                 start_date=start_date, end_date=end_date)


# ═══════════════════════════════════════════════
# 六、资金流向
# ═══════════════════════════════════════════════

def moneyflow(ts_code, start_date="", end_date="") -> pd.DataFrame:
    """个股资金流向"""
    return _call("moneyflow", ts_code=ts_code,
                 start_date=start_date, end_date=end_date)


def moneyflow_hsgt(start_date="", end_date="", hs_type="") -> pd.DataFrame:
    """沪深港通资金流向"""
    return _call("moneyflow_hsgt", start_date=start_date,
                 end_date=end_date, hs_type=hs_type)


# ═══════════════════════════════════════════════
# 七、特色数据
# ═══════════════════════════════════════════════

def share_float(ts_code="", trade_date="", start_date="", end_date="") -> pd.DataFrame:
    """限售股解禁"""
    return _call("share_float", ts_code=ts_code, trade_date=trade_date,
                 start_date=start_date, end_date=end_date)


def stk_limit(ts_code="", trade_date="", start_date="", end_date="") -> pd.DataFrame:
    """涨跌停价格"""
    return _call("stk_limit", ts_code=ts_code, trade_date=trade_date,
                 start_date=start_date, end_date=end_date)


def stk_factor(ts_code="", trade_date="", start_date="", end_date="") -> pd.DataFrame:
    """股票因子数据"""
    return _call("stk_factor", ts_code=ts_code, trade_date=trade_date,
                 start_date=start_date, end_date=end_date)
