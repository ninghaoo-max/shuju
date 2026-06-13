"""A股市场数据源 - 基于 AKShare 全量 A 股接口"""

import akshare as ak
import pandas as pd

# ═══════════════════════════════════════════════
# 一、市场总貌
# ═══════════════════════════════════════════════

def market_sse_summary() -> pd.DataFrame:
    """上交所股票数据总貌"""
    return ak.stock_sse_summary()

def market_sse_daily(date: str = None) -> pd.DataFrame:
    """上交所每日成交概况, date: YYYYMMDD"""
    return ak.stock_sse_deal_daily(date=date)

def market_szse_summary(date: str = None) -> pd.DataFrame:
    """深交所证券类别统计, date: YYYYMMDD"""
    return ak.stock_szse_summary(date=date)

def market_szse_area_summary(date: str = None) -> pd.DataFrame:
    """深交所地区交易排序, date: YYYYMM"""
    return ak.stock_szse_area_summary(date=date)

def market_szse_sector_summary(symbol: str = "当月", date: str = None) -> pd.DataFrame:
    """深交所股票行业成交, symbol: 当月/当年"""
    return ak.stock_szse_sector_summary(symbol=symbol, date=date)

# ═══════════════════════════════════════════════
# 二、个股信息与行情报价
# ═══════════════════════════════════════════════

def stock_info(symbol: str) -> pd.DataFrame:
    """个股基本信息(东财)"""
    return ak.stock_individual_info_em(symbol=symbol)

def stock_info_xq(symbol: str) -> pd.DataFrame:
    """个股信息(雪球), symbol: SH601127"""
    return ak.stock_individual_basic_info_xq(symbol=symbol)

def bid_ask(symbol: str) -> pd.DataFrame:
    """行情报价(买卖五档)"""
    return ak.stock_bid_ask_em(symbol=symbol)

# ═══════════════════════════════════════════════
# 三、实时行情
# ═══════════════════════════════════════════════

def realtime_quotes() -> pd.DataFrame:
    """沪深京A股实时行情(东财)"""
    return ak.stock_zh_a_spot_em()

def realtime_sh() -> pd.DataFrame:
    """沪A股实时行情"""
    return ak.stock_sh_a_spot_em()

def realtime_sz() -> pd.DataFrame:
    """深A股实时行情"""
    return ak.stock_sz_a_spot_em()

def realtime_bj() -> pd.DataFrame:
    """京A股实时行情"""
    return ak.stock_bj_a_spot_em()

def realtime_new() -> pd.DataFrame:
    """新股实时行情"""
    return ak.stock_new_a_spot_em()

def realtime_cy() -> pd.DataFrame:
    """创业板实时行情"""
    return ak.stock_cy_a_spot_em()

def realtime_kc() -> pd.DataFrame:
    """科创板实时行情"""
    return ak.stock_kc_a_spot_em()

def realtime_sina() -> pd.DataFrame:
    """A股实时行情(新浪)"""
    return ak.stock_zh_a_spot()

def realtime_xq(symbol: str) -> pd.DataFrame:
    """个股实时行情(雪球)"""
    return ak.stock_individual_spot_xq(symbol=symbol)

def realtime_ab_compare() -> pd.DataFrame:
    """AB股对比"""
    return ak.stock_zh_ab_comparison_em()

# ═══════════════════════════════════════════════
# 四、历史行情
# ═══════════════════════════════════════════════

def history_daily(symbol: str, period: str = "daily",
                  start: str = None, end: str = None,
                  adjust: str = "qfq") -> pd.DataFrame:
    """历史日线(东财), period: daily/weekly/monthly, adjust: qfq/hfq/ None"""
    return ak.stock_zh_a_hist(
        symbol=symbol, period=period,
        start_date=start, end_date=end, adjust=adjust,
    )

def history_daily_sina(symbol: str) -> pd.DataFrame:
    """历史日线(新浪)"""
    return ak.stock_zh_a_daily(symbol=symbol)

def history_daily_tx(symbol: str) -> pd.DataFrame:
    """历史日线(腾讯)"""
    return ak.stock_zh_a_hist_tx(symbol=symbol)

def history_minute(symbol: str, period: str = "5") -> pd.DataFrame:
    """分钟历史, period: 1/5/15/30/60"""
    return ak.stock_zh_a_hist_min_em(
        symbol=symbol, period=period, adjust="qfq",
    )

def history_pre_minute(symbol: str) -> pd.DataFrame:
    """盘前数据"""
    return ak.stock_zh_a_hist_pre_min_em(symbol=symbol)

def intraday(symbol: str) -> pd.DataFrame:
    """日内分时数据(东财)"""
    return ak.stock_intraday_em(symbol=symbol)

def intraday_sina(symbol: str) -> pd.DataFrame:
    """日内分时数据(新浪)"""
    return ak.stock_intraday_sina(symbol=symbol)

def history_tick(symbol: str) -> pd.DataFrame:
    """历史分笔数据(腾讯)"""
    return ak.stock_zh_a_tick_tx_js(symbol=symbol)

# ═══════════════════════════════════════════════
# 五、同行比较
# ═══════════════════════════════════════════════

def peer_growth(symbol: str) -> pd.DataFrame:
    """成长性比较"""
    return ak.stock_zh_growth_comparison_em(symbol=symbol)

def peer_valuation(symbol: str) -> pd.DataFrame:
    """估值比较"""
    return ak.stock_zh_valuation_comparison_em(symbol=symbol)

def peer_dupont(symbol: str) -> pd.DataFrame:
    """杜邦分析比较"""
    return ak.stock_zh_dupont_comparison_em(symbol=symbol)

def peer_scale(symbol: str) -> pd.DataFrame:
    """公司规模比较"""
    return ak.stock_zh_scale_comparison_em(symbol=symbol)

# ═══════════════════════════════════════════════
# 六、资金流向
# ═══════════════════════════════════════════════

def moneyflow_individual(symbol: str) -> pd.DataFrame:
    """个股资金流向"""
    return ak.stock_individual_fund_flow(stock=symbol, market="sh")

def moneyflow_individual_rank() -> pd.DataFrame:
    """个股资金流排行"""
    return ak.stock_individual_fund_flow_rank()

def moneyflow_main() -> pd.DataFrame:
    """主力资金流"""
    return ak.stock_main_fund_flow()

def moneyflow_market() -> pd.DataFrame:
    """大盘资金流"""
    return ak.stock_market_fund_flow()

def moneyflow_industry() -> pd.DataFrame:
    """行业资金流"""
    return ak.stock_fund_flow_industry()

def moneyflow_concept() -> pd.DataFrame:
    """概念资金流"""
    return ak.stock_fund_flow_concept()

def moneyflow_big_deal() -> pd.DataFrame:
    """大单资金流"""
    return ak.stock_fund_flow_big_deal()

# ═══════════════════════════════════════════════
# 七、沪深港通
# ═══════════════════════════════════════════════

def north_flow() -> pd.DataFrame:
    """北向资金净流入"""
    return ak.stock_hsgt_fund_flow_summary_em()

def south_flow() -> pd.DataFrame:
    """南向资金净流入"""
    return ak.stock_hsgt_fund_flow_summary_em()

def hsgt_summary() -> pd.DataFrame:
    """沪深港通资金概况"""
    return ak.stock_hsgt_fund_flow_summary_em()

def hsgt_hist() -> pd.DataFrame:
    """沪深港通历史数据"""
    return ak.stock_hsgt_hist_em()

def hsgt_individual() -> pd.DataFrame:
    """沪深港通个股排行"""
    return ak.stock_hsgt_individual_em()

def hsgt_individual_detail(symbol: str) -> pd.DataFrame:
    """沪深港通个股详情, symbol: 600519"""
    return ak.stock_hsgt_individual_detail_em(symbol=symbol)

def hsgt_board_rank() -> pd.DataFrame:
    """沪深港通板块排行"""
    return ak.stock_hsgt_board_rank_em()

def hsgt_stock_statistics() -> pd.DataFrame:
    """沪深港通每日个股统计"""
    return ak.stock_hsgt_stock_statistics_em()

def hsgt_institution_statistics() -> pd.DataFrame:
    """沪深港通机构排行"""
    return ak.stock_hsgt_institution_statistics_em()

def hsgt_hold_stock() -> pd.DataFrame:
    """沪深港通持股"""
    return ak.stock_hsgt_hold_stock_em()

def hsgt_fund_minute() -> pd.DataFrame:
    """沪深港通分时数据"""
    return ak.stock_hsgt_fund_min_em()

# ═══════════════════════════════════════════════
# 八、龙虎榜
# ═══════════════════════════════════════════════

def longhu_detail(date: str = None) -> pd.DataFrame:
    """龙虎榜详情, date: YYYYMMDD"""
    return ak.stock_lhb_detail_em(start_date=date, end_date=date)

def longhu_stock_detail(symbol: str) -> pd.DataFrame:
    """龙虎榜个股详情"""
    return ak.stock_lhb_stock_detail_em(symbol=symbol)

def longhu_stock_statistic() -> pd.DataFrame:
    """龙虎榜个股统计"""
    return ak.stock_lhb_stock_statistic_em()

def longhu_yyb_rank() -> pd.DataFrame:
    """龙虎榜营业部排行"""
    return ak.stock_lhb_yybph_em()

def longhu_jg_statistic() -> pd.DataFrame:
    """龙虎榜机构统计"""
    return ak.stock_lhb_jgstatistic_em()

def longhu_trader_statistic() -> pd.DataFrame:
    """龙虎榜交易商统计"""
    return ak.stock_lhb_traderstatistic_em()

# ═══════════════════════════════════════════════
# 九、大宗交易
# ═══════════════════════════════════════════════

def blocktrade_summary() -> pd.DataFrame:
    """大宗交易市场统计"""
    return ak.stock_dzjy_sctj()

def blocktrade_daily_detail() -> pd.DataFrame:
    """大宗交易每日明细"""
    return ak.stock_dzjy_mrmx()

def blocktrade_daily_stat() -> pd.DataFrame:
    """大宗交易每日统计"""
    return ak.stock_dzjy_mrtj()

def blocktrade_active() -> pd.DataFrame:
    """大宗交易活跃A股"""
    return ak.stock_dzjy_hygtj()

# ═══════════════════════════════════════════════
# 十、融资融券
# ═══════════════════════════════════════════════

def margin_sse() -> pd.DataFrame:
    """上交所融资融券"""
    return ak.stock_margin_sse()

def margin_szse() -> pd.DataFrame:
    """深交所融资融券"""
    return ak.stock_margin_szse()

def margin_detail_sse(date: str = None) -> pd.DataFrame:
    """上交所融资融券明细, date: YYYYMMDD"""
    return ak.stock_margin_detail_sse(date=date)

def margin_detail_szse(date: str = None) -> pd.DataFrame:
    """深交所融资融券明细"""
    return ak.stock_margin_detail_szse(date=date)

def margin_account_info() -> pd.DataFrame:
    """两融账户信息"""
    return ak.stock_margin_account_info()

# ═══════════════════════════════════════════════
# 十一、板块(行业/概念)
# ═══════════════════════════════════════════════

def sector_industry_list() -> pd.DataFrame:
    """行业板块列表"""
    return ak.stock_board_industry_name_em()

def sector_concept_list() -> pd.DataFrame:
    """概念板块列表"""
    return ak.stock_board_concept_name_em()

def sector_industry_quotes() -> pd.DataFrame:
    """行业板块实时行情"""
    return ak.stock_board_industry_spot_em()

def sector_concept_quotes() -> pd.DataFrame:
    """概念板块实时行情"""
    return ak.stock_board_concept_spot_em()

def sector_industry_cons(symbol: str) -> pd.DataFrame:
    """行业板块成分股, symbol: 行业板块名称"""
    return ak.stock_board_industry_cons_em(sector=symbol)

def sector_concept_cons(symbol: str) -> pd.DataFrame:
    """概念板块成分股, symbol: 概念板块名称"""
    return ak.stock_board_concept_cons_em(sector=symbol)

def sector_industry_hist(symbol: str, period: str = "daily",
                         start: str = None, end: str = None) -> pd.DataFrame:
    """行业板块历史行情"""
    return ak.stock_board_industry_hist_em(
        sector=symbol, period=period,
        start_date=start, end_date=end,
    )

def sector_concept_hist(symbol: str, period: str = "daily",
                        start: str = None, end: str = None) -> pd.DataFrame:
    """概念板块历史行情"""
    return ak.stock_board_concept_hist_em(
        sector=symbol, period=period,
        start_date=start, end_date=end,
    )

def sector_industry_hist_min(symbol: str, period: str = "5") -> pd.DataFrame:
    """行业板块分钟行情"""
    return ak.stock_board_industry_hist_min_em(sector=symbol, period=period)

def sector_concept_hist_min(symbol: str, period: str = "5") -> pd.DataFrame:
    """概念板块分钟行情"""
    return ak.stock_board_concept_hist_min_em(sector=symbol, period=period)

# ═══════════════════════════════════════════════
# 十二、涨停板行情
# ═══════════════════════════════════════════════

def zt_pool() -> pd.DataFrame:
    """涨停股池"""
    return ak.stock_zt_pool_em()

def zt_pool_previous() -> pd.DataFrame:
    """昨日涨停股池"""
    return ak.stock_zt_pool_previous_em()

def zt_pool_strong() -> pd.DataFrame:
    """强势股池"""
    return ak.stock_zt_pool_strong_em()

def zt_pool_sub_new() -> pd.DataFrame:
    """次新股池"""
    return ak.stock_zt_pool_sub_new_em()

def zt_pool_dtgc() -> pd.DataFrame:
    """跌停股池"""
    return ak.stock_zt_pool_dtgc_em()

def zt_pool_zbgc() -> pd.DataFrame:
    """炸板股池"""
    return ak.stock_zt_pool_zbgc_em()

# ═══════════════════════════════════════════════
# 十三、基本面-财务
# ═══════════════════════════════════════════════

def yjbb() -> pd.DataFrame:
    """业绩报表"""
    return ak.stock_yjbb_em()

def yjkb() -> pd.DataFrame:
    """业绩快报"""
    return ak.stock_yjkb_em()

def yjyg() -> pd.DataFrame:
    """业绩预告"""
    return ak.stock_yjyg_em()

def yysj() -> pd.DataFrame:
    """预约披露时间"""
    return ak.stock_yysj_em()

def financials(symbol: str) -> pd.DataFrame:
    """主要财务指标(同花顺)"""
    return ak.stock_financial_abstract_ths(symbol=symbol)

def financial_analysis_indicator(symbol: str) -> pd.DataFrame:
    """财务指标分析"""
    return ak.stock_financial_analysis_indicator(symbol=symbol)

def financial_analysis_indicator_em(symbol: str) -> pd.DataFrame:
    """财务指标分析(东财)"""
    return ak.stock_financial_analysis_indicator_em(symbol=symbol)

def balance_sheet(symbol: str, period: str = "年度") -> pd.DataFrame:
    """资产负债表, period: 年度/中期"""
    return ak.stock_balance_sheet_by_report_em(symbol=symbol, period=period)

def profit_sheet(symbol: str, period: str = "年度") -> pd.DataFrame:
    """利润表"""
    return ak.stock_profit_sheet_by_report_em(symbol=symbol, period=period)

def cash_flow_sheet(symbol: str, period: str = "年度") -> pd.DataFrame:
    """现金流量表"""
    return ak.stock_cash_flow_sheet_by_report_em(symbol=symbol, period=period)

# ═══════════════════════════════════════════════
# 十四、基本面-股东
# ═══════════════════════════════════════════════

def gdhs() -> pd.DataFrame:
    """股东户数"""
    return ak.stock_zh_a_gdhs()

def gdhs_detail(symbol: str) -> pd.DataFrame:
    """股东户数详情"""
    return ak.stock_zh_a_gdhs_detail_em(symbol=symbol)

def top10_holders(symbol: str) -> pd.DataFrame:
    """十大股东"""
    return ak.stock_gdfx_top_10_em(symbol=symbol)

def top10_free_holders(symbol: str) -> pd.DataFrame:
    """十大流通股东"""
    return ak.stock_gdfx_free_top_10_em(symbol=symbol)

def restricted_release_queue() -> pd.DataFrame:
    """限售解禁"""
    return ak.stock_restricted_release_queue_em()

def restricted_release_detail() -> pd.DataFrame:
    """限售解禁明细"""
    return ak.stock_restricted_release_detail_em()

def restricted_release_summary() -> pd.DataFrame:
    """限售解禁概况"""
    return ak.stock_restricted_release_summary_em()

def ggcg(symbol: str) -> pd.DataFrame:
    """高管持股变动"""
    return ak.stock_ggcg_em(symbol=symbol)

# ═══════════════════════════════════════════════
# 十五、分红
# ═══════════════════════════════════════════════

def dividend() -> pd.DataFrame:
    """分红配送(东财)"""
    return ak.stock_fhps_em()

def dividend_detail(symbol: str) -> pd.DataFrame:
    """分红配送详情(东财)"""
    return ak.stock_fhps_detail_em(symbol=symbol)

def dividend_cninfo(symbol: str) -> pd.DataFrame:
    """分红(巨潮)"""
    return ak.stock_dividend_cninfo(symbol=symbol)

def history_dividend(symbol: str) -> pd.DataFrame:
    """历史分红"""
    return ak.stock_history_dividend(symbol=symbol)

# ═══════════════════════════════════════════════
# 十六、新股
# ═══════════════════════════════════════════════

def new_stock_list() -> pd.DataFrame:
    """新股上市"""
    return ak.stock_xgsglb_em()

def dxsyl() -> pd.DataFrame:
    """打新收益率"""
    return ak.stock_dxsyl_em()

def ipo_declare() -> pd.DataFrame:
    """新股申购与中签"""
    return ak.stock_ipo_declare_em()

def ipo_review() -> pd.DataFrame:
    """新股上会信息"""
    return ak.stock_ipo_review_em()

# ═══════════════════════════════════════════════
# 十七、股票列表
# ═══════════════════════════════════════════════

def stock_list_a() -> pd.DataFrame:
    """A股列表(代码+名称)"""
    return ak.stock_info_a_code_name()

def stock_list_sh() -> pd.DataFrame:
    """上证列表"""
    return ak.stock_info_sh_name_code()

def stock_list_sz() -> pd.DataFrame:
    """深证列表"""
    return ak.stock_info_sz_name_code()

def stock_list_bj() -> pd.DataFrame:
    """北证列表"""
    return ak.stock_info_bj_name_code()

def stock_list_st() -> pd.DataFrame:
    """ST股列表"""
    return ak.stock_zh_a_st_em()

def stock_list_stop() -> pd.DataFrame:
    """停复牌列表"""
    return ak.stock_zh_a_stop_em()

# ═══════════════════════════════════════════════
# 十八、技术指标与异动
# ═══════════════════════════════════════════════

def rank_cxg() -> pd.DataFrame:
    """创新高"""
    return ak.stock_rank_cxg_ths()

def rank_cxd() -> pd.DataFrame:
    """创新低"""
    return ak.stock_rank_cxd_ths()

def rank_lxsz() -> pd.DataFrame:
    """连续上涨"""
    return ak.stock_rank_lxsz_ths()

def rank_lxxd() -> pd.DataFrame:
    """连续下跌"""
    return ak.stock_rank_lxxd_ths()

def rank_ljqd() -> pd.DataFrame:
    """持续放量"""
    return ak.stock_rank_ljqd_ths()

def rank_ljqs() -> pd.DataFrame:
    """持续缩量"""
    return ak.stock_rank_ljqs_ths()

def rank_xstp() -> pd.DataFrame:
    """向上突破"""
    return ak.stock_rank_xstp_ths()

def rank_xxtp() -> pd.DataFrame:
    """向下突破"""
    return ak.stock_rank_xxtp_ths()

def rank_xzjp() -> pd.DataFrame:
    """量价齐升"""
    return ak.stock_rank_xzjp_ths()

def rank_cxsl() -> pd.DataFrame:
    """量价齐跌"""
    return ak.stock_rank_cxsl_ths()

def high_low_statistics() -> pd.DataFrame:
    """创新高新低统计"""
    return ak.stock_a_high_low_statistics()

def below_net_asset_statistics() -> pd.DataFrame:
    """破净股统计"""
    return ak.stock_a_below_net_asset_statistics()

def change_hand(limit: str = "3天") -> pd.DataFrame:
    """盘口异动, limit: 3天/5天/10天"""
    return ak.stock_zh_a_gbjg_em(limit=limit)

# ═══════════════════════════════════════════════
# 十九、估值指标
# ═══════════════════════════════════════════════

def valuation() -> pd.DataFrame:
    """A股估值(PE/PB等)"""
    return ak.stock_market_pe_lg()

def market_pe_lg() -> pd.DataFrame:
    """主板市盈率"""
    return ak.stock_market_pe_lg()

def market_pb_lg() -> pd.DataFrame:
    """主板市净率"""
    return ak.stock_market_pb_lg()

def index_pe_lg() -> pd.DataFrame:
    """指数市盈率"""
    return ak.stock_index_pe_lg()

def index_pb_lg() -> pd.DataFrame:
    """指数市净率"""
    return ak.stock_index_pb_lg()

def a_ttm_lyr() -> pd.DataFrame:
    """A股等权重与中位数市盈率"""
    return ak.stock_a_ttm_lyr()

def a_all_pb() -> pd.DataFrame:
    """A股等权重与中位数市净率"""
    return ak.stock_a_all_pb()

def congestion() -> pd.DataFrame:
    """大盘拥挤度"""
    return ak.stock_a_congestion_lg()

def gxl_lg() -> pd.DataFrame:
    """股债利差"""
    return ak.stock_a_gxl_lg()

def buffett_index() -> pd.DataFrame:
    """巴菲特指标"""
    return ak.stock_buffett_index_lg()

def individual_valuation(symbol: str) -> pd.DataFrame:
    """个股估值"""
    return ak.stock_value_em(symbol=symbol)

# ═══════════════════════════════════════════════
# 二十、商誉
# ═══════════════════════════════════════════════

def sy_profile() -> pd.DataFrame:
    """商誉市场概况"""
    return ak.stock_sy_profile_em()

def sy_yq() -> pd.DataFrame:
    """商誉减值预期明细"""
    return ak.stock_sy_yq_em()

def sy_jz(symbol: str) -> pd.DataFrame:
    """个股商誉减值明细"""
    return ak.stock_sy_jz_em(symbol=symbol)

def sy_detail(symbol: str) -> pd.DataFrame:
    """个股商誉明细"""
    return ak.stock_sy_em(symbol=symbol)

def sy_industry() -> pd.DataFrame:
    """行业商誉"""
    return ak.stock_sy_hy_em()

# ═══════════════════════════════════════════════
# 二十一、股票质押
# ═══════════════════════════════════════════════

def gpzy_profile() -> pd.DataFrame:
    """股权质押市场概况"""
    return ak.stock_gpzy_profile_em()

def gpzy_pledge_ratio() -> pd.DataFrame:
    """上市公司质押比例"""
    return ak.stock_gpzy_pledge_ratio_em()

def gpzy_industry() -> pd.DataFrame:
    """质押行业分布"""
    return ak.stock_gpzy_industry_data_em()

def gpzy_individual_detail(symbol: str) -> pd.DataFrame:
    """个股质押明细"""
    return ak.stock_gpzy_individual_pledge_ratio_detail_em(symbol=symbol)

# ═══════════════════════════════════════════════
# 二十二、分析师与机构推荐
# ═══════════════════════════════════════════════

def analyst_rank() -> pd.DataFrame:
    """分析师指数排行"""
    return ak.stock_analyst_rank_em()

def analyst_detail(year: str = None) -> pd.DataFrame:
    """分析师详情"""
    return ak.stock_analyst_detail_em(year=year)

def institute_recommend() -> pd.DataFrame:
    """机构推荐"""
    return ak.stock_institute_recommend()

def profit_forecast(symbol: str) -> pd.DataFrame:
    """盈利预测(东财)"""
    return ak.stock_profit_forecast_em(symbol=symbol)

# ═══════════════════════════════════════════════
# 二十三、ESG 评级
# ═══════════════════════════════════════════════

def esg_rate() -> pd.DataFrame:
    """ESG 评级数据(中证)"""
    return ak.stock_esg_rate_sina()

def esg_msci() -> pd.DataFrame:
    """MSCI ESG 评级"""
    return ak.stock_esg_msci_sina()

def esg_hz() -> pd.DataFrame:
    """华证 ESG 评级"""
    return ak.stock_esg_hz_sina()

# ═══════════════════════════════════════════════
# 二十四、其他数据
# ═══════════════════════════════════════════════

def stock_news(symbol: str = None) -> pd.DataFrame:
    """个股新闻"""
    return ak.stock_news_em(symbol=symbol)

def stock_hot_rank() -> pd.DataFrame:
    """个股人气排行"""
    return ak.stock_hot_rank_em()

def stock_hot_up() -> pd.DataFrame:
    """热搜股票"""
    return ak.stock_hot_up_em()

def repurchase() -> pd.DataFrame:
    """股票回购"""
    return ak.stock_repurchase_em()

def changes() -> pd.DataFrame:
    """股票更名"""
    return ak.stock_changes_em()

def research_report(symbol: str) -> pd.DataFrame:
    """个股研报"""
    return ak.stock_research_report_em(symbol=symbol)

def hold_change_cninfo(symbol: str) -> pd.DataFrame:
    """股东增减持(巨潮)"""
    return ak.stock_hold_change_cninfo(symbol=symbol)
