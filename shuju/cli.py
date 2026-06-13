import click
import pandas as pd
from pathlib import Path

from . import __version__
from .config import load_config, save_config
from .utils.output import console, display, save, ensure_df
from .sources import api as api_mod, ashare as ashare_mod, macro as macro_mod, web as web_mod, index as index_mod, tushare as tushare_mod, mcp_client as mcp_mod, news as news_mod


class AliasedGroup(click.Group):
    def get_command(self, ctx, cmd_name):
        rv = click.Group.get_command(self, ctx, cmd_name)
        if rv is not None:
            return rv
        matches = [x for x in self.list_commands(ctx) if x.startswith(cmd_name)]
        if len(matches) == 1:
            return click.Group.get_command(self, ctx, matches[0])
        ctx.fail(f"未知命令: {cmd_name}")
        return None


@click.group(cls=AliasedGroup)
@click.version_option(__version__, "-V", "--version", prog_name="shuju")
def cli():
    """shuju - 量化交易数据源 CLI"""


@cli.command()
def sources():
    """列出所有可用数据源"""
    df = api_mod.list_sources()
    display(df, "可用数据源")


@cli.command()
@click.argument("keyword")
@click.option("-s", "--source", help="限定数据源名称")
def search(keyword, source):
    """搜索数据源函数"""
    df = api_mod.search(keyword, source)
    if df.empty:
        console.print("[yellow]未匹配到任何函数[/]")
        return
    display(df, f"搜索: {keyword}")


@cli.command()
@click.argument("source")
@click.argument("func_name")
@click.option("-p", "--param", multiple=True,
              help="参数 key=value, 可多次使用")
@click.option("-o", "--output", help="输出文件路径")
@click.option("-f", "--format", "fmt", type=click.Choice(["csv", "json", "table"]),
              default="table", help="输出格式")
@click.option("--save", "do_save", is_flag=True, help="保存到默认输出目录")
def call(source, func_name, param, output, fmt, do_save):
    """调用数据源函数"""
    kwargs = {}
    for p in param:
        if "=" not in p:
            console.print(f"[red]参数格式错误: {p}, 需 key=value")
            return
        k, v = p.split("=", 1)
        kwargs[k] = v

    result = api_mod.call(source, func_name, **kwargs)
    df = ensure_df(result, f"{source}.{func_name}")
    if df is None:
        return

    if fmt == "table" and not output and not do_save:
        display(df, f"{source}.{func_name}")
        return

    if output:
        ext = Path(output).suffix.lstrip(".") or fmt
        save(df, output, fmt=ext)
    elif do_save:
        cfg = load_config()
        out_dir = Path(cfg["output"]["dir"])
        path = out_dir / f"{source}_{func_name}.{fmt}"
        save(df, path, fmt=fmt)
    elif fmt == "json":
        print(df.to_json(orient="records", force_ascii=False))
    elif fmt == "csv":
        print(df.to_csv(index=False))
    else:
        display(df, f"{source}.{func_name}")


@cli.group(cls=AliasedGroup)
def config():
    """配置管理"""


@config.command()
def show():
    """显示当前配置"""
    cfg = load_config()
    import yaml
    console.print(yaml.safe_dump(cfg, allow_unicode=True, indent=2))


@config.command()
@click.option("--output-dir", help="默认输出目录")
@click.option("--output-format", type=click.Choice(["csv", "json", "excel"]),
              help="默认输出格式")
@click.option("--timeout", type=int, help="网络超时(秒)")
@click.option("--retries", type=int, help="重试次数")
@click.option("--proxy", help="代理地址")
@click.option("--mcp-url", help="MCP 服务器 URL")
@click.option("--tushare-token", help="Tushare Pro token")
def set(**kwargs):
    """设置配置项"""
    cfg = load_config()
    changed = False
    if kwargs.get("output_dir"):
        cfg["output"]["dir"] = kwargs["output_dir"]
        changed = True
    if kwargs.get("output_format"):
        cfg["output"]["format"] = kwargs["output_format"]
        changed = True
    if kwargs.get("timeout"):
        cfg["network"]["timeout"] = kwargs["timeout"]
        changed = True
    if kwargs.get("retries"):
        cfg["network"]["retries"] = kwargs["retries"]
        changed = True
    if kwargs.get("proxy"):
        cfg["network"]["proxy"] = kwargs["proxy"]
        changed = True
    if kwargs.get("mcp_url"):
        cfg["mcp"]["tushare_url"] = kwargs["mcp_url"]
        changed = True
    if kwargs.get("tushare_token"):
        cfg["tushare"]["token"] = kwargs["tushare_token"]
        changed = True
    if changed:
        save_config(cfg)
        console.print("[green]V 配置已更新")
    else:
        console.print("[yellow]未指定配置项")


@config.command()
def reset():
    """重置配置为默认"""
    from .config import DEFAULT_CONFIG
    save_config(DEFAULT_CONFIG.copy())
    console.print("[green]V 配置已重置")


@cli.group(cls=AliasedGroup)
def ashare():
    """A股市场数据"""


# ── 市场总貌 ──

@ashare.command("mkt-sse")
def _mkt_sse():
    """上交所市场总貌"""
    df = ensure_df(ashare_mod.market_sse_summary(), "上交所总貌")
    if df is not None:
        display(df, "上交所股票数据总貌")


@ashare.command("mkt-sse-daily")
@click.option("--date", "-d", help="日期 YYYYMMDD")
def _mkt_sse_daily(date):
    """上交所每日成交概况"""
    df = ensure_df(ashare_mod.market_sse_daily(date), "上交所每日")
    if df is not None:
        display(df, "上交所每日成交概况")


@ashare.command("mkt-szse")
@click.option("--date", "-d", help="日期 YYYYMMDD")
def _mkt_szse(date):
    """深交所市场总貌"""
    df = ensure_df(ashare_mod.market_szse_summary(date), "深交所总貌")
    if df is not None:
        display(df, "深交所证券类别统计")


# ── 实时行情 ──

@ashare.command("realtime")
def _realtime():
    """沪深京A股实时行情"""
    df = ensure_df(ashare_mod.realtime_quotes(), "实时行情")
    if df is not None:
        display(df, "A股实时行情")


@ashare.command("realtime-sh")
def _realtime_sh():
    """沪A股实时行情"""
    df = ensure_df(ashare_mod.realtime_sh(), "沪A实时行情")
    if df is not None:
        display(df, "沪A实时行情")


@ashare.command("realtime-sz")
def _realtime_sz():
    """深A股实时行情"""
    df = ensure_df(ashare_mod.realtime_sz(), "深A实时行情")
    if df is not None:
        display(df, "深A实时行情")


@ashare.command("realtime-bj")
def _realtime_bj():
    """京A股实时行情"""
    df = ensure_df(ashare_mod.realtime_bj(), "京A实时行情")
    if df is not None:
        display(df, "京A实时行情")


@ashare.command("realtime-kc")
def _realtime_kc():
    """科创板实时行情"""
    df = ensure_df(ashare_mod.realtime_kc(), "科创板行情")
    if df is not None:
        display(df, "科创板实时行情")


@ashare.command("realtime-cy")
def _realtime_cy():
    """创业板实时行情"""
    df = ensure_df(ashare_mod.realtime_cy(), "创业板行情")
    if df is not None:
        display(df, "创业板实时行情")


# ── 历史行情 ──

@ashare.command("history")
@click.argument("symbol")
@click.option("--start", "-s", help="开始日期 YYYYMMDD")
@click.option("--end", "-e", help="结束日期 YYYYMMDD")
@click.option("--period", "-p", default="daily",
              type=click.Choice(["daily", "weekly", "monthly"]),
              help="周期")
@click.option("--adjust", "-a", default="qfq",
              type=click.Choice(["qfq", "hfq", ""]),
              help="复权方式")
def _history(symbol, start, end, period, adjust):
    """个股历史日线(东财)"""
    df = ensure_df(
        ashare_mod.history_daily(symbol, period, start, end, adjust or None),
        "历史行情",
    )
    if df is not None:
        display(df, f"{symbol} 历史行情")


@ashare.command("minute")
@click.argument("symbol")
@click.option("--period", "-p", default="5",
              type=click.Choice(["1", "5", "15", "30", "60"]),
              help="分钟级别")
def _minute(symbol, period):
    """个股分钟历史行情"""
    df = ensure_df(ashare_mod.history_minute(symbol, period), "分钟行情")
    if df is not None:
        display(df, f"{symbol} {period}分钟")


@ashare.command("tick")
@click.argument("symbol")
def _tick(symbol):
    """历史分笔数据"""
    df = ensure_df(ashare_mod.history_tick(symbol), "分笔数据")
    if df is not None:
        display(df, f"{symbol} 历史分笔")


# ── 个股信息与行情报价 ──

@ashare.command("info")
@click.argument("symbol")
def _info(symbol):
    """个股基本信息(东财)"""
    df = ensure_df(ashare_mod.stock_info(symbol), "个股信息")
    if df is not None:
        display(df, f"{symbol} 基本信息")


@ashare.command("bid-ask")
@click.argument("symbol")
def _bid_ask(symbol):
    """行情报价(买卖五档)"""
    df = ensure_df(ashare_mod.bid_ask(symbol), "行情报价")
    if df is not None:
        display(df, f"{symbol} 五档行情")


# ── 同行比较 ──

@ashare.command("peer-growth")
@click.argument("symbol")
def _peer_growth(symbol):
    """成长性比较"""
    df = ensure_df(ashare_mod.peer_growth(symbol), "成长性比较")
    if df is not None:
        display(df, f"{symbol} 成长性比较")


@ashare.command("peer-valuation")
@click.argument("symbol")
def _peer_valuation(symbol):
    """估值比较"""
    df = ensure_df(ashare_mod.peer_valuation(symbol), "估值比较")
    if df is not None:
        display(df, f"{symbol} 估值比较")


@ashare.command("peer-dupont")
@click.argument("symbol")
def _peer_dupont(symbol):
    """杜邦分析比较"""
    df = ensure_df(ashare_mod.peer_dupont(symbol), "杜邦分析")
    if df is not None:
        display(df, f"{symbol} 杜邦分析")


@ashare.command("peer-scale")
@click.argument("symbol")
def _peer_scale(symbol):
    """公司规模比较"""
    df = ensure_df(ashare_mod.peer_scale(symbol), "公司规模")
    if df is not None:
        display(df, f"{symbol} 公司规模")


# ── 资金流向 ──

@ashare.command("mf")
@click.argument("symbol")
def _mf(symbol):
    """个股资金流向"""
    df = ensure_df(ashare_mod.moneyflow_individual(symbol), "资金流向")
    if df is not None:
        display(df, f"{symbol} 资金流向")


@ashare.command("mf-rank")
def _mf_rank():
    """个股资金流排行"""
    df = ensure_df(ashare_mod.moneyflow_individual_rank(), "资金流排行")
    if df is not None:
        display(df, "个股资金流排行")


@ashare.command("mf-market")
def _mf_market():
    """大盘资金流"""
    df = ensure_df(ashare_mod.moneyflow_market(), "大盘资金流")
    if df is not None:
        display(df, "大盘资金流")


@ashare.command("mf-industry")
def _mf_industry():
    """行业资金流"""
    df = ensure_df(ashare_mod.moneyflow_industry(), "行业资金流")
    if df is not None:
        display(df, "行业资金流")


@ashare.command("mf-concept")
def _mf_concept():
    """概念资金流"""
    df = ensure_df(ashare_mod.moneyflow_concept(), "概念资金流")
    if df is not None:
        display(df, "概念资金流")


# ── 沪深港通 ──

@ashare.command("northflow")
def _northflow():
    """北向资金净流入"""
    df = ensure_df(ashare_mod.north_flow(), "北向资金")
    if df is not None:
        display(df, "北向资金净流入")


@ashare.command("southflow")
def _southflow():
    """南向资金净流入"""
    df = ensure_df(ashare_mod.south_flow(), "南向资金")
    if df is not None:
        display(df, "南向资金净流入")


@ashare.command("hsgt-summary")
def _hsgt_summary():
    """沪深港通资金概况"""
    df = ensure_df(ashare_mod.hsgt_summary(), "沪深港通概况")
    if df is not None:
        display(df, "沪深港通资金概况")


@ashare.command("hsgt-hist")
def _hsgt_hist():
    """沪深港通历史数据"""
    df = ensure_df(ashare_mod.hsgt_hist(), "沪深港通历史")
    if df is not None:
        display(df, "沪深港通历史数据")


@ashare.command("hsgt-individual")
def _hsgt_individual():
    """沪深港通个股排行"""
    df = ensure_df(ashare_mod.hsgt_individual(), "沪深港通个股")
    if df is not None:
        display(df, "沪深港通个股排行")


@ashare.command("hsgt-hold")
def _hsgt_hold():
    """沪深港通持股"""
    df = ensure_df(ashare_mod.hsgt_hold_stock(), "沪深港通持股")
    if df is not None:
        display(df, "沪深港通持股")


# ── 龙虎榜 ──

@ashare.command("lhb")
@click.option("--date", "-d", help="日期 YYYYMMDD")
def _lhb(date):
    """龙虎榜详情"""
    df = ensure_df(ashare_mod.longhu_detail(date), "龙虎榜")
    if df is not None:
        display(df, "龙虎榜详情")


@ashare.command("lhb-stock")
@click.argument("symbol")
def _lhb_stock(symbol):
    """龙虎榜个股详情"""
    df = ensure_df(ashare_mod.longhu_stock_detail(symbol), "龙虎榜个股")
    if df is not None:
        display(df, f"{symbol} 龙虎榜详情")


@ashare.command("lhb-yyb")
def _lhb_yyb():
    """龙虎榜营业部排行"""
    df = ensure_df(ashare_mod.longhu_yyb_rank(), "营业部排行")
    if df is not None:
        display(df, "龙虎榜营业部排行")


# ── 大宗交易 ──

@ashare.command("dzjy")
def _dzjy():
    """大宗交易市场统计"""
    df = ensure_df(ashare_mod.blocktrade_summary(), "大宗交易")
    if df is not None:
        display(df, "大宗交易市场统计")


@ashare.command("dzjy-detail")
def _dzjy_detail():
    """大宗交易每日明细"""
    df = ensure_df(ashare_mod.blocktrade_daily_detail(), "大宗交易明细")
    if df is not None:
        display(df, "大宗交易每日明细")


# ── 融资融券 ──

@ashare.command("margin-sse")
def _margin_sse():
    """上交所融资融券"""
    df = ensure_df(ashare_mod.margin_sse(), "上交所两融")
    if df is not None:
        display(df, "上交所融资融券")


@ashare.command("margin-szse")
def _margin_szse():
    """深交所融资融券"""
    df = ensure_df(ashare_mod.margin_szse(), "深交所两融")
    if df is not None:
        display(df, "深交所融资融券")


# ── 板块 ──

@ashare.command("industry-list")
def _industry_list():
    """行业板块列表"""
    df = ensure_df(ashare_mod.sector_industry_list(), "行业板块")
    if df is not None:
        display(df, "行业板块列表")


@ashare.command("concept-list")
def _concept_list():
    """概念板块列表"""
    df = ensure_df(ashare_mod.sector_concept_list(), "概念板块")
    if df is not None:
        display(df, "概念板块列表")


@ashare.command("industry")
def _industry():
    """行业板块实时行情"""
    df = ensure_df(ashare_mod.sector_industry_quotes(), "行业板块行情")
    if df is not None:
        display(df, "行业板块实时行情")


@ashare.command("concept")
def _concept():
    """概念板块实时行情"""
    df = ensure_df(ashare_mod.sector_concept_quotes(), "概念板块行情")
    if df is not None:
        display(df, "概念板块实时行情")


@ashare.command("industry-cons")
@click.argument("name")
def _industry_cons(name):
    """行业板块成分股"""
    df = ensure_df(ashare_mod.sector_industry_cons(name), "行业成分")
    if df is not None:
        display(df, f"{name} 成分股")


@ashare.command("concept-cons")
@click.argument("name")
def _concept_cons(name):
    """概念板块成分股"""
    df = ensure_df(ashare_mod.sector_concept_cons(name), "概念成分")
    if df is not None:
        display(df, f"{name} 成分股")


# ── 涨停板 ──

@ashare.command("zt-pool")
def _zt_pool():
    """涨停股池"""
    df = ensure_df(ashare_mod.zt_pool(), "涨停股池")
    if df is not None:
        display(df, "涨停股池")


@ashare.command("zt-pool-yes")
def _zt_pool_yes():
    """昨日涨停股池"""
    df = ensure_df(ashare_mod.zt_pool_previous(), "昨日涨停")
    if df is not None:
        display(df, "昨日涨停股池")


@ashare.command("zt-pool-strong")
def _zt_pool_strong():
    """强势股池"""
    df = ensure_df(ashare_mod.zt_pool_strong(), "强势股池")
    if df is not None:
        display(df, "强势股池")


@ashare.command("dt-pool")
def _dt_pool():
    """跌停股池"""
    df = ensure_df(ashare_mod.zt_pool_dtgc(), "跌停股池")
    if df is not None:
        display(df, "跌停股池")


@ashare.command("zb-pool")
def _zb_pool():
    """炸板股池"""
    df = ensure_df(ashare_mod.zt_pool_zbgc(), "炸板股池")
    if df is not None:
        display(df, "炸板股池")


# ── 基本面-财务 ──

@ashare.command("yjbb")
def _yjbb():
    """业绩报表"""
    df = ensure_df(ashare_mod.yjbb(), "业绩报表")
    if df is not None:
        display(df, "业绩报表")


@ashare.command("yjkb")
def _yjkb():
    """业绩快报"""
    df = ensure_df(ashare_mod.yjkb(), "业绩快报")
    if df is not None:
        display(df, "业绩快报")


@ashare.command("yjyg")
def _yjyg():
    """业绩预告"""
    df = ensure_df(ashare_mod.yjyg(), "业绩预告")
    if df is not None:
        display(df, "业绩预告")


@ashare.command("finance")
@click.argument("symbol")
def _finance(symbol):
    """主要财务指标(同花顺)"""
    df = ensure_df(ashare_mod.financials(symbol), "财务指标")
    if df is not None:
        display(df, f"{symbol} 财务指标")


@ashare.command("fin-indicator")
@click.argument("symbol")
def _fin_indicator(symbol):
    """财务指标分析"""
    df = ensure_df(ashare_mod.financial_analysis_indicator(symbol), "财务分析")
    if df is not None:
        display(df, f"{symbol} 财务指标分析")


@ashare.command("balance-sheet")
@click.argument("symbol")
@click.option("--period", "-p", default="年度", type=click.Choice(["年度", "中期"]))
def _balance_sheet(symbol, period):
    """资产负债表"""
    df = ensure_df(ashare_mod.balance_sheet(symbol, period), "资产负债表")
    if df is not None:
        display(df, f"{symbol} 资产负债表")


@ashare.command("profit-sheet")
@click.argument("symbol")
@click.option("--period", "-p", default="年度", type=click.Choice(["年度", "中期"]))
def _profit_sheet(symbol, period):
    """利润表"""
    df = ensure_df(ashare_mod.profit_sheet(symbol, period), "利润表")
    if df is not None:
        display(df, f"{symbol} 利润表")


@ashare.command("cashflow-sheet")
@click.argument("symbol")
@click.option("--period", "-p", default="年度", type=click.Choice(["年度", "中期"]))
def _cashflow_sheet(symbol, period):
    """现金流量表"""
    df = ensure_df(ashare_mod.cash_flow_sheet(symbol, period), "现金流量表")
    if df is not None:
        display(df, f"{symbol} 现金流量表")


# ── 股东 ──

@ashare.command("gdhs")
def _gdhs():
    """股东户数"""
    df = ensure_df(ashare_mod.gdhs(), "股东户数")
    if df is not None:
        display(df, "股东户数")


@ashare.command("gdhs-detail")
@click.argument("symbol")
def _gdhs_detail(symbol):
    """股东户数详情"""
    df = ensure_df(ashare_mod.gdhs_detail(symbol), "股东户数详情")
    if df is not None:
        display(df, f"{symbol} 股东户数详情")


@ashare.command("top10")
@click.argument("symbol")
def _top10(symbol):
    """十大股东"""
    df = ensure_df(ashare_mod.top10_holders(symbol), "十大股东")
    if df is not None:
        display(df, f"{symbol} 十大股东")


@ashare.command("top10-free")
@click.argument("symbol")
def _top10_free(symbol):
    """十大流通股东"""
    df = ensure_df(ashare_mod.top10_free_holders(symbol), "十大流通股东")
    if df is not None:
        display(df, f"{symbol} 十大流通股东")


@ashare.command("restricted")
def _restricted():
    """限售解禁"""
    df = ensure_df(ashare_mod.restricted_release_queue(), "限售解禁")
    if df is not None:
        display(df, "限售解禁")


# ── 分红 ──

@ashare.command("dividend")
def _dividend():
    """分红配送(东财)"""
    df = ensure_df(ashare_mod.dividend(), "分红配送")
    if df is not None:
        display(df, "分红配送")


@ashare.command("dividend-detail")
@click.argument("symbol")
def _dividend_detail(symbol):
    """分红配送详情"""
    df = ensure_df(ashare_mod.dividend_detail(symbol), "分红详情")
    if df is not None:
        display(df, f"{symbol} 分红配送详情")


# ── 新股 ──

@ashare.command("new-stock")
def _new_stock():
    """新股上市"""
    df = ensure_df(ashare_mod.new_stock_list(), "新股上市")
    if df is not None:
        display(df, "新股上市")


@ashare.command("dxsyl")
def _dxsyl():
    """打新收益率"""
    df = ensure_df(ashare_mod.dxsyl(), "打新收益率")
    if df is not None:
        display(df, "打新收益率")


@ashare.command("ipo-declare")
def _ipo_declare():
    """新股申购与中签"""
    df = ensure_df(ashare_mod.ipo_declare(), "新股申购")
    if df is not None:
        display(df, "新股申购与中签")


# ── 股票列表 ──

@ashare.command("list-a")
def _list_a():
    """A股列表(代码+名称)"""
    df = ensure_df(ashare_mod.stock_list_a(), "A股列表")
    if df is not None:
        display(df, "A股列表")


@ashare.command("list-st")
def _list_st():
    """ST股列表"""
    df = ensure_df(ashare_mod.stock_list_st(), "ST股列表")
    if df is not None:
        display(df, "ST股列表")


@ashare.command("list-stop")
def _list_stop():
    """停复牌列表"""
    df = ensure_df(ashare_mod.stock_list_stop(), "停复牌列表")
    if df is not None:
        display(df, "停复牌列表")


# ── 技术指标 ──

@ashare.command("rank-cxg")
def _rank_cxg():
    """创新高"""
    df = ensure_df(ashare_mod.rank_cxg(), "创新高")
    if df is not None:
        display(df, "创新高股票")


@ashare.command("rank-cxd")
def _rank_cxd():
    """创新低"""
    df = ensure_df(ashare_mod.rank_cxd(), "创新低")
    if df is not None:
        display(df, "创新低股票")


@ashare.command("rank-lxsz")
def _rank_lxsz():
    """连续上涨"""
    df = ensure_df(ashare_mod.rank_lxsz(), "连续上涨")
    if df is not None:
        display(df, "连续上涨股票")


@ashare.command("rank-lxxd")
def _rank_lxxd():
    """连续下跌"""
    df = ensure_df(ashare_mod.rank_lxxd(), "连续下跌")
    if df is not None:
        display(df, "连续下跌股票")


# ── 估值 ──

@ashare.command("valuation")
def _valuation():
    """A股估值(PE/PB)"""
    df = ensure_df(ashare_mod.valuation(), "估值数据")
    if df is not None:
        display(df, "A股估值")


@ashare.command("pe-market")
def _pe_market():
    """主板市盈率"""
    df = ensure_df(ashare_mod.market_pe_lg(), "主板PE")
    if df is not None:
        display(df, "主板市盈率")


@ashare.command("pb-market")
def _pb_market():
    """主板市净率"""
    df = ensure_df(ashare_mod.market_pb_lg(), "主板PB")
    if df is not None:
        display(df, "主板市净率")


@ashare.command("gxl")
def _gxl():
    """股债利差"""
    df = ensure_df(ashare_mod.gxl_lg(), "股债利差")
    if df is not None:
        display(df, "股债利差")


@ashare.command("buffett")
def _buffett():
    """巴菲特指标"""
    df = ensure_df(ashare_mod.buffett_index(), "巴菲特指标")
    if df is not None:
        display(df, "巴菲特指标")


@ashare.command("i-valuation")
@click.argument("symbol")
def _i_valuation(symbol):
    """个股估值"""
    df = ensure_df(ashare_mod.individual_valuation(symbol), "个股估值")
    if df is not None:
        display(df, f"{symbol} 估值")


# ── 商誉 ──

@ashare.command("sy-profile")
def _sy_profile():
    """商誉市场概况"""
    df = ensure_df(ashare_mod.sy_profile(), "商誉概况")
    if df is not None:
        display(df, "商誉市场概况")


@ashare.command("sy-yq")
def _sy_yq():
    """商誉减值预期"""
    df = ensure_df(ashare_mod.sy_yq(), "商誉减值")
    if df is not None:
        display(df, "商誉减值预期")


# ── 热搜/异动 ──

@ashare.command("hot-rank")
def _hot_rank():
    """个股人气排行"""
    df = ensure_df(ashare_mod.stock_hot_rank(), "人气排行")
    if df is not None:
        display(df, "个股人气排行")


@ashare.command("hot-up")
def _hot_up():
    """热搜股票"""
    df = ensure_df(ashare_mod.stock_hot_up(), "热搜股票")
    if df is not None:
        display(df, "热搜股票")


@ashare.command("repurchase")
def _repurchase():
    """股票回购"""
    df = ensure_df(ashare_mod.repurchase(), "股票回购")
    if df is not None:
        display(df, "股票回购")


@ashare.command("research")
@click.argument("symbol")
def _research(symbol):
    """个股研报"""
    df = ensure_df(ashare_mod.research_report(symbol), "个股研报")
    if df is not None:
        display(df, f"{symbol} 研报")


@cli.group(cls=AliasedGroup)
def macro():
    """宏观经济数据"""


@macro.command("gdp")
def _gdp():
    """GDP数据"""
    df = ensure_df(macro_mod.gdp(), "GDP")
    if df is not None:
        display(df, "中国GDP")


@macro.command("cpi")
def _cpi():
    """CPI数据"""
    df = ensure_df(macro_mod.cpi(), "CPI")
    if df is not None:
        display(df, "CPI")


@macro.command("pmi")
def _pmi():
    """PMI数据"""
    df = ensure_df(macro_mod.pmi(), "PMI")
    if df is not None:
        display(df, "PMI")


@macro.command("lpr")
def _lpr():
    """LPR利率"""
    df = ensure_df(macro_mod.interest_rate(), "LPR")
    if df is not None:
        display(df, "LPR利率")


@macro.command("money")
def _money():
    """货币供应量 M0/M1/M2"""
    df = ensure_df(macro_mod.money_supply(), "货币供应")
    if df is not None:
        display(df, "货币供应量")


@macro.command("reserve")
def _reserve():
    """外汇储备"""
    df = ensure_df(macro_mod.foreign_reserve(), "外汇储备")
    if df is not None:
        display(df, "外汇储备")


@macro.command("shibor")
def _shibor():
    """Shibor拆借利率"""
    df = ensure_df(macro_mod.shibor(), "Shibor")
    if df is not None:
        display(df, "Shibor")


@macro.command("social-finance")
def _social():
    """社会融资规模"""
    df = ensure_df(macro_mod.social_financing(), "社会融资")
    if df is not None:
        display(df, "社会融资规模")


@macro.command("industry")
def _industry():
    """工业增加值"""
    df = ensure_df(macro_mod.industrial_production(), "工业增加值")
    if df is not None:
        display(df, "工业增加值")


@macro.command("retail")
def _retail():
    """社会消费品零售总额"""
    df = ensure_df(macro_mod.retail_sales(), "零售总额")
    if df is not None:
        display(df, "社会消费品零售总额")


@macro.command("cci")
def _cci():
    """消费者信心指数"""
    df = ensure_df(macro_mod.cci(), "消费者信心")
    if df is not None:
        display(df, "消费者信心指数")


@macro.command("fx")
def _fx():
    """人民币即期汇率"""
    df = ensure_df(macro_mod.fx_spot(), "汇率")
    if df is not None:
        display(df, "人民币即期汇率")


@cli.group(cls=AliasedGroup)
def index():
    """指数数据"""


@index.command("info")
def _index_info():
    """指数信息一览表"""
    df = ensure_df(index_mod.info(), "指数信息")
    if df is not None:
        display(df, "指数信息一览表")


@index.command("a-spot")
@click.option("--symbol", "-s", default="上证系列指数",
              help="指数类型: 沪深重要指数/上证系列指数/深证系列指数/中证系列指数")
def _a_spot(symbol):
    """A股指数实时行情(东财)"""
    df = ensure_df(index_mod.a_spot_em(symbol), "A股指数")
    if df is not None:
        display(df, f"{symbol} 实时行情")


@index.command("a-spot-sina")
def _a_spot_sina():
    """A股指数实时行情(新浪)"""
    df = ensure_df(index_mod.a_spot_sina(), "A股指数")
    if df is not None:
        display(df, "A股指数实时行情(新浪)")


@index.command("a-hist")
@click.argument("symbol")
@click.option("--start", "-s", help="开始日期 YYYYMMDD")
@click.option("--end", "-e", help="结束日期 YYYYMMDD")
def _a_hist(symbol, start, end):
    """指数历史日线(东财), symbol: sz399552"""
    df = ensure_df(index_mod.a_hist_em(symbol, start or "19900101", end or "20500101"), "指数历史")
    if df is not None:
        display(df, f"{symbol} 历史日线")


@index.command("a-hist-tx")
@click.argument("symbol")
@click.option("--start", "-s", help="开始日期 YYYYMMDD")
@click.option("--end", "-e", help="结束日期 YYYYMMDD")
def _a_hist_tx(symbol, start, end):
    """指数历史日线(腾讯), symbol: sh000001"""
    df = ensure_df(index_mod.a_hist_tx(symbol, start or "", end or ""), "指数历史")
    if df is not None:
        display(df, f"{symbol} 历史日线(腾讯)")


@index.command("a-hist-sw")
@click.argument("symbol")
@click.option("--period", "-p", default="daily",
              type=click.Choice(["daily", "weekly", "monthly"]),
              help="周期")
@click.option("--start", "-s", default="19700101", help="开始日期 YYYYMMDD")
@click.option("--end", "-e", default="22220101", help="结束日期 YYYYMMDD")
def _a_hist_sw(symbol, period, start, end):
    """指数历史行情(东财通用), symbol: 000016"""
    df = ensure_df(index_mod.a_hist(symbol, period, start, end), "指数历史")
    if df is not None:
        display(df, f"{symbol} 历史行情({period})")


@index.command("a-hist-min")
@click.argument("symbol")
@click.option("--period", "-p", default="5",
              type=click.Choice(["1", "5", "15", "30", "60"]),
              help="分钟级别")
def _a_hist_min(symbol, period):
    """指数分钟行情, symbol: 399006"""
    df = ensure_df(index_mod.a_hist_min(symbol, period), "分钟行情")
    if df is not None:
        display(df, f"{symbol} {period}分钟")


@index.command("a-hist-cs")
@click.argument("symbol")
def _a_hist_cs(symbol):
    """中证指数历史行情, symbol: 000300"""
    df = ensure_df(index_mod.a_hist_csindex(symbol), "中证历史")
    if df is not None:
        display(df, f"{symbol} 中证指数历史")


@index.command("cons")
@click.argument("symbol")
def _cons(symbol):
    """指数成分股, symbol: 000300"""
    df = ensure_df(index_mod.cons(symbol), "成分股")
    if df is not None:
        display(df, f"{symbol} 成分股")


@index.command("cons-cs")
@click.argument("symbol")
def _cons_cs(symbol):
    """指数成分股(中证), symbol: 000300"""
    df = ensure_df(index_mod.cons_csindex(symbol), "成分股")
    if df is not None:
        display(df, f"{symbol} 成分股(中证)")


@index.command("cons-weight")
@click.argument("symbol")
def _cons_weight(symbol):
    """指数成分权重(中证)"""
    df = ensure_df(index_mod.cons_weight_csindex(symbol), "成分权重")
    if df is not None:
        display(df, f"{symbol} 成分权重")


@index.command("hk-spot")
def _hk_spot():
    """港股指数实时(东财)"""
    df = ensure_df(index_mod.hk_spot_em(), "港股指数")
    if df is not None:
        display(df, "港股指数实时行情")


@index.command("hk-hist")
@click.argument("symbol")
def _hk_hist(symbol):
    """港股指数历史, symbol: HSTECF2L"""
    df = ensure_df(index_mod.hk_hist_em(symbol), "港股指数历史")
    if df is not None:
        display(df, f"{symbol} 历史行情")


@index.command("us-hist")
@click.option("--symbol", "-s", default=".INX",
              type=click.Choice([".INX", ".IXIC", ".DJI", ".NDX"]),
              help="美股指数")
def _us_hist(symbol):
    """美股指数历史"""
    df = ensure_df(index_mod.us_hist(symbol), "美股指数")
    if df is not None:
        display(df, f"{symbol} 历史行情")


@index.command("global-spot")
def _global_spot():
    """全球指数实时行情"""
    df = ensure_df(index_mod.global_spot(), "全球指数")
    if df is not None:
        display(df, "全球指数实时行情")


@index.command("global-hist")
@click.argument("symbol")
def _global_hist(symbol):
    """全球指数历史(东财), symbol: 美元指数"""
    df = ensure_df(index_mod.global_hist_em(symbol), "全球指数历史")
    if df is not None:
        display(df, f"{symbol} 历史行情")


@index.command("global-names")
def _global_names():
    """全球指数名称对照表"""
    df = ensure_df(index_mod.global_name_table(), "指数对照")
    if df is not None:
        display(df, "全球指数名称对照表")


@cli.group(cls=AliasedGroup)
def web():
    """通用 Web 抓取"""


@web.command("fetch")
@click.argument("url")
@click.option("--selector", "-s", help="CSS 选择器")
@click.option("--attr", "-a", help="提取的属性值")
@click.option("--output", "-o", type=click.Choice(["text", "json", "html"]),
              default="text", help="响应格式")
def _fetch(url, selector, attr, output):
    """抓取网页内容"""
    result = web_mod.fetch(url, output=output)
    if result is None:
        return
    if selector and output in ("text", "html"):
        parsed = web_mod.parse_html(result, selector, attr)
        df = ensure_df(parsed, "解析结果")
        if df is not None:
            display(df, f"提取: {selector}")
    elif output == "json":
        if isinstance(result, list):
            df = pd.DataFrame(result)
            display(df, "JSON数据")
        else:
            console.print(result)
    else:
        df = pd.DataFrame([{"content": result[:2000]}])
        display(df, "原始内容(前2000字符)")


@web.command("tables")
@click.argument("url")
def _tables(url):
    """提取网页表格"""
    html = web_mod.fetch(url)
    if html is None:
        return
    tables = web_mod.extract_tables(html)
    if not tables:
        console.print("[yellow]未找到表格")
        return
    for t in tables:
        if t["rows"]:
            df = pd.DataFrame(t["rows"][1:], columns=t["rows"][0])
            display(df, f"表格 #{t['index']}")


# ═════════════════════════════════════════════════════
# Tushare Pro 数据源
# ═════════════════════════════════════════════════════

@cli.group(cls=AliasedGroup)
def tushare():
    """Tushare Pro 数据"""

@tushare.command("init")
@click.option("--token", "-t", help="Tushare token")
def _ts_init(token):
    """初始化 Tushare 连接(测试 token)"""
    try:
        from .sources.tushare import init
        init(token=token)
        # 简单调用测试
        result = tushare_mod.stock_basic(exchange="SSE", list_status="L")
        if result is not None and not result.empty:
            console.print(f"[green]V Tushare 连接成功, 共 {len(result)} 条记录")
        else:
            console.print("[yellow]Tushare 返回空数据")
    except Exception as e:
        console.print(f"[red]Tushare 初始化失败: {e}")

# ── 基础数据 ──

@tushare.command("stock-basic")
@click.option("--exchange", "-e", default="", help="SSE/SZSE/BSE, 默认全部")
@click.option("--status", "-s", default="L", help="L上市/D退市/P暂停")
def _ts_stock_basic(exchange, status):
    """股票基础信息列表"""
    df = ensure_df(tushare_mod.stock_basic(exchange=exchange, list_status=status), "股票基础信息")
    if df is not None:
        display(df, "股票基础信息")

@tushare.command("trade-cal")
@click.option("--exchange", "-e", default="SSE", help="SSE/SZSE")
@click.option("--start", "-s", default="20250101", help="开始日期 YYYYMMDD")
@click.option("--end", "-E", default="20261231", help="结束日期 YYYYMMDD")
def _ts_trade_cal(exchange, start, end):
    """交易日历"""
    df = ensure_df(tushare_mod.trade_cal(exchange=exchange, start_date=start, end_date=end), "交易日历")
    if df is not None:
        display(df, f"{exchange} 交易日历")

# ── 行情数据 ──

@tushare.command("daily")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期 YYYYMMDD")
@click.option("--end", "-e", default="", help="结束日期 YYYYMMDD")
@click.option("--adj", "-a", default="", help="qfq前复权/hfq后复权")
def _ts_daily(ts_code, start, end, adj):
    """日线行情, ts_code: 股票代码.SH/.SZ"""
    df = ensure_df(tushare_mod.daily(ts_code=ts_code, start_date=start, end_date=end, adj=adj), "日线行情")
    if df is not None:
        display(df, f"{ts_code} 日线行情")

@tushare.command("weekly")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_weekly(ts_code, start, end):
    """周线行情"""
    df = ensure_df(tushare_mod.weekly(ts_code=ts_code, start_date=start, end_date=end), "周线行情")
    if df is not None:
        display(df, f"{ts_code} 周线")

@tushare.command("monthly")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_monthly(ts_code, start, end):
    """月线行情"""
    df = ensure_df(tushare_mod.monthly(ts_code=ts_code, start_date=start, end_date=end), "月线行情")
    if df is not None:
        display(df, f"{ts_code} 月线")

@tushare.command("daily-basic")
@click.option("--ts-code", "-t", default="", help="股票代码")
@click.option("--trade-date", "-d", default="", help="交易日期 YYYYMMDD")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_daily_basic(ts_code, trade_date, start, end):
    """每日指标(换手率/量比/市盈率等)"""
    df = ensure_df(tushare_mod.daily_basic(ts_code=ts_code, trade_date=trade_date, start_date=start, end_date=end), "每日指标")
    if df is not None:
        display(df, "每日指标")

@tushare.command("adj-factor")
@click.option("--ts-code", "-t", default="", help="股票代码")
@click.option("--trade-date", "-d", default="", help="交易日期 YYYYMMDD")
def _ts_adj_factor(ts_code, trade_date):
    """复权因子"""
    df = ensure_df(tushare_mod.adj_factor(ts_code=ts_code, trade_date=trade_date), "复权因子")
    if df is not None:
        display(df, "复权因子")

@tushare.command("suspend")
@click.option("--ts-code", "-t", default="", help="股票代码")
@click.option("--trade-date", "-d", default="", help="交易日期")
def _ts_suspend(ts_code, trade_date):
    """停复牌信息"""
    df = ensure_df(tushare_mod.suspend_d(ts_code=ts_code, trade_date=trade_date), "停复牌")
    if df is not None:
        display(df, "停复牌信息")

# ── 指数 ──

@tushare.command("index-basic")
@click.option("--market", "-m", default="SSE", help="SSE/SZSE")
def _ts_index_basic(market):
    """指数基本信息"""
    df = ensure_df(tushare_mod.index_basic(market=market), "指数基本信息")
    if df is not None:
        display(df, f"{market} 指数基本信息")

@tushare.command("index-daily")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_index_daily(ts_code, start, end):
    """指数日线行情, ts_code: 000001.SH"""
    df = ensure_df(tushare_mod.index_daily(ts_code=ts_code, start_date=start, end_date=end), "指数日线")
    if df is not None:
        display(df, f"{ts_code} 指数日线")

@tushare.command("index-weight")
@click.argument("index_code")
@click.option("--trade-date", "-d", default="", help="交易日期")
def _ts_index_weight(index_code, trade_date):
    """指数成分和权重, index_code: 000300.SH"""
    df = ensure_df(tushare_mod.index_weight(index_code=index_code, trade_date=trade_date), "指数权重")
    if df is not None:
        display(df, f"{index_code} 成分权重")

# ── 财务数据 ──

@tushare.command("income")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_income(ts_code, start, end):
    """利润表"""
    df = ensure_df(tushare_mod.income(ts_code=ts_code, start_date=start, end_date=end), "利润表")
    if df is not None:
        display(df, f"{ts_code} 利润表")

@tushare.command("balance-sheet")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_balance_sheet(ts_code, start, end):
    """资产负债表"""
    df = ensure_df(tushare_mod.balancesheet(ts_code=ts_code, start_date=start, end_date=end), "资产负债表")
    if df is not None:
        display(df, f"{ts_code} 资产负债表")

@tushare.command("cashflow")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_cashflow(ts_code, start, end):
    """现金流量表"""
    df = ensure_df(tushare_mod.cashflow(ts_code=ts_code, start_date=start, end_date=end), "现金流量表")
    if df is not None:
        display(df, f"{ts_code} 现金流量表")

@tushare.command("forecast")
@click.option("--ts-code", "-t", default="", help="股票代码")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_forecast(ts_code, start, end):
    """业绩预告"""
    df = ensure_df(tushare_mod.forecast(ts_code=ts_code, start_date=start, end_date=end), "业绩预告")
    if df is not None:
        display(df, "业绩预告")

@tushare.command("express")
@click.option("--ts-code", "-t", default="", help="股票代码")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_express(ts_code, start, end):
    """业绩快报"""
    df = ensure_df(tushare_mod.express(ts_code=ts_code, start_date=start, end_date=end), "业绩快报")
    if df is not None:
        display(df, "业绩快报")

@tushare.command("dividend")
@click.option("--ts-code", "-t", default="", help="股票代码")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_dividend(ts_code, start, end):
    """分红送股"""
    df = ensure_df(tushare_mod.dividend(ts_code=ts_code, start_date=start, end_date=end), "分红送股")
    if df is not None:
        display(df, "分红送股")

@tushare.command("fina-indicator")
@click.option("--ts-code", "-t", default="", help="股票代码")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_fina_indicator(ts_code, start, end):
    """财务指标数据"""
    df = ensure_df(tushare_mod.fina_indicator(ts_code=ts_code, start_date=start, end_date=end), "财务指标")
    if df is not None:
        display(df, "财务指标")

@tushare.command("fina-mainbz")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
@click.option("--type", "-T", "type_code", default="", help="P产品/D地区/I行业")
def _ts_fina_mainbz(ts_code, start, end, type_code):
    """主营业务构成"""
    df = ensure_df(tushare_mod.fina_mainbz(ts_code=ts_code, start_date=start, end_date=end, type_code=type_code), "主营构成")
    if df is not None:
        display(df, f"{ts_code} 主营业务构成")

# ── 市场参考 ──

@tushare.command("margin")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_margin(start, end):
    """融资融券汇总"""
    df = ensure_df(tushare_mod.margin(start_date=start, end_date=end), "融资融券汇总")
    if df is not None:
        display(df, "融资融券交易汇总")

@tushare.command("margin-detail")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_margin_detail(start, end):
    """融资融券明细"""
    df = ensure_df(tushare_mod.margin_detail(start_date=start, end_date=end), "融资融券明细")
    if df is not None:
        display(df, "融资融券交易明细")

@tushare.command("top10")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_top10(ts_code, start, end):
    """前十大股东"""
    df = ensure_df(tushare_mod.top10_holders(ts_code=ts_code, start_date=start, end_date=end), "十大股东")
    if df is not None:
        display(df, f"{ts_code} 前十大股东")

@tushare.command("top10-float")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_top10_float(ts_code, start, end):
    """前十大流通股东"""
    df = ensure_df(tushare_mod.top10_floatholders(ts_code=ts_code, start_date=start, end_date=end), "十大流通股东")
    if df is not None:
        display(df, f"{ts_code} 前十大流通股东")

@tushare.command("holder-number")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_holder_number(ts_code, start, end):
    """股东人数"""
    df = ensure_df(tushare_mod.stk_holdernumber(ts_code=ts_code, start_date=start, end_date=end), "股东人数")
    if df is not None:
        display(df, f"{ts_code} 股东人数")

@tushare.command("concept")
def _ts_concept():
    """概念股分类"""
    df = ensure_df(tushare_mod.concept(), "概念分类")
    if df is not None:
        display(df, "概念股分类")

@tushare.command("concept-detail")
@click.option("--concept-code", "-c", default="", help="概念分类代码")
@click.option("--ts-code", "-t", default="", help="股票代码")
def _ts_concept_detail(concept_code, ts_code):
    """概念股明细(成分股)"""
    df = ensure_df(tushare_mod.concept_detail(concept_code=concept_code, ts_code=ts_code), "概念明细")
    if df is not None:
        display(df, "概念股明细")

@tushare.command("block-trade")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_block_trade(start, end):
    """大宗交易"""
    df = ensure_df(tushare_mod.block_trade(start_date=start, end_date=end), "大宗交易")
    if df is not None:
        display(df, "大宗交易")

@tushare.command("stk-mkt")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_stk_mkt(start, end):
    """市场交易统计"""
    df = ensure_df(tushare_mod.stk_mkt(start_date=start, end_date=end), "市场统计")
    if df is not None:
        display(df, "市场交易统计")

# ── 资金流向 ──

@tushare.command("moneyflow")
@click.argument("ts_code")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_moneyflow(ts_code, start, end):
    """个股资金流向"""
    df = ensure_df(tushare_mod.moneyflow(ts_code=ts_code, start_date=start, end_date=end), "资金流向")
    if df is not None:
        display(df, f"{ts_code} 资金流向")

@tushare.command("moneyflow-hsgt")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
@click.option("--hs-type", "-t", default="", help="SH沪股通/SZ深股通")
def _ts_moneyflow_hsgt(start, end, hs_type):
    """沪深港通资金流向"""
    df = ensure_df(tushare_mod.moneyflow_hsgt(start_date=start, end_date=end, hs_type=hs_type), "沪深港通")
    if df is not None:
        display(df, "沪深港通资金流向")

# ── 特色数据 ──

@tushare.command("share-float")
@click.option("--ts-code", "-t", default="", help="股票代码")
@click.option("--start", "-s", default="", help="开始日期")
@click.option("--end", "-e", default="", help="结束日期")
def _ts_share_float(ts_code, start, end):
    """限售股解禁"""
    df = ensure_df(tushare_mod.share_float(ts_code=ts_code, start_date=start, end_date=end), "限售解禁")
    if df is not None:
        display(df, "限售股解禁")

@tushare.command("stk-limit")
@click.option("--ts-code", "-t", default="", help="股票代码")
@click.option("--trade-date", "-d", default="", help="交易日期")
def _ts_stk_limit(ts_code, trade_date):
    """涨跌停价格"""
    df = ensure_df(tushare_mod.stk_limit(ts_code=ts_code, trade_date=trade_date), "涨跌停")
    if df is not None:
        display(df, "涨跌停价格")

# ═════════════════════════════════════════════════════
# Tushare MCP (Model Context Protocol) 数据源
# ═════════════════════════════════════════════════════

@cli.group(cls=AliasedGroup)
def tushare_mcp():
    """Tushare MCP 数据"""

@tushare_mcp.command("init")
@click.option("--url", "-u", help="MCP 服务器 URL")
def _tm_init(url):
    """初始化 MCP 连接测试"""
    if url:
        from .config import load_config, save_config
        cfg = load_config()
        cfg["mcp"]["tushare_url"] = url
        save_config(cfg)
    try:
        tools = mcp_mod.tools()
        console.print(f"[green]V MCP 连接成功, 可用工具: {len(tools)} 个")
    except Exception as e:
        console.print(f"[red]MCP 连接失败: {e}")

@tushare_mcp.command("tools")
@click.option("--search", "-s", help="搜索关键词")
def _tm_tools(search):
    """列出 MCP 可用工具"""
    if search:
        df = mcp_mod.search(search)
    else:
        df = mcp_mod.tools()
    if df is not None and not df.empty:
        display(df, "MCP 工具列表")
    else:
        console.print("[yellow]未找到工具")

@tushare_mcp.command("call")
@click.argument("tool_name")
@click.option("--param", "-p", multiple=True, help="参数 key=value, 可多次使用")
def _tm_call(tool_name, param):
    """调用 MCP 工具"""
    kwargs = {}
    for p in param:
        if "=" not in p:
            console.print(f"[red]参数格式错误: {p}, 需 key=value")
            return
        k, v = p.split("=", 1)
        kwargs[k] = v
    try:
        result = mcp_mod.call(tool_name, **kwargs)
        if isinstance(result, list):
            df = pd.DataFrame(result)
            display(df, f"MCP: {tool_name}")
        elif isinstance(result, dict):
            display(pd.DataFrame([result]), f"MCP: {tool_name}")
        else:
            console.print(result)
    except Exception as e:
        console.print(f"[red]调用失败: {e}")

# ═════════════════════════════════════════════════════
# 新闻数据
# ═════════════════════════════════════════════════════

@cli.group(cls=AliasedGroup)
def news():
    """新闻数据"""

@news.command("main")
def _news_main():
    """财经新闻头条(财新)"""
    df = ensure_df(news_mod.main(), "财经新闻")
    if df is not None:
        display(df, "财经新闻头条")

@news.command("economic")
@click.option("--date", "-d", default="", help="日期 YYYYMMDD, 默认当天")
def _news_economic(date):
    """经济日历新闻(百度)"""
    df = ensure_df(news_mod.economic(date=date or None), "经济日历")
    if df is not None:
        display(df, "经济日历新闻")

@news.command("dividend-notify")
@click.option("--date", "-d", default="", help="日期 YYYYMMDD, 默认当天")
def _news_dividend(date):
    """分红配送通知(百度)"""
    df = ensure_df(news_mod.dividend_notify(date=date or None), "分红通知")
    if df is not None:
        display(df, "分红配送通知")

@news.command("suspend-notify")
@click.option("--date", "-d", default="", help="日期 YYYYMMDD, 默认当天")
def _news_suspend(date):
    """停复牌通知(百度)"""
    df = ensure_df(news_mod.suspend_notify(date=date or None), "停复牌通知")
    if df is not None:
        display(df, "停复牌通知")

if __name__ == "__main__":
    cli()
