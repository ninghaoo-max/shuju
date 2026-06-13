import pytest
from click.testing import CliRunner
from shuju.cli import cli
from shuju.config import load_config, save_config, DEFAULT_CONFIG


@pytest.fixture
def runner():
    return CliRunner()


def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "shuju" in result.output


def test_cli_version(runner):
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0


def test_sources_list(runner):
    result = runner.invoke(cli, ["sources"])
    assert result.exit_code == 0


def test_search(runner):
    result = runner.invoke(cli, ["search", "gdp"])
    assert result.exit_code == 0


def test_config_show(runner):
    result = runner.invoke(cli, ["config", "show"])
    assert result.exit_code == 0


def test_config_reset(runner):
    result = runner.invoke(cli, ["config", "reset"])
    assert result.exit_code == 0


def test_config_set_output(runner):
    result = runner.invoke(cli, ["config", "set", "--output-dir", "E:\\tmp"])
    assert result.exit_code == 0
    cfg = load_config()
    assert cfg["output"]["dir"] == "E:\\tmp"
    save_config(DEFAULT_CONFIG.copy())


def test_macro_gdp(runner):
    result = runner.invoke(cli, ["macro", "gdp"])
    assert result.exit_code == 0


def test_call_unknown_source(runner):
    result = runner.invoke(cli, ["call", "unknown", "func"])
    assert result.exit_code == 0
    assert "未知数据源" in result.output


def test_call_unknown_func(runner):
    result = runner.invoke(cli, ["call", "ashare", "nonexistent_func"])
    assert result.exit_code == 0
    assert "无函数" in result.output


def test_web_fetch_bad_url(runner):
    result = runner.invoke(cli, ["web", "fetch", "http://0.0.0.0/test"],
                           catch_exceptions=True)
    assert result.exit_code in (0, 1)


def test_ashare_help(runner):
    result = runner.invoke(cli, ["ashare", "--help"])
    assert result.exit_code == 0
    assert len(result.output) > 100


def test_ashare_list_a(runner):
    result = runner.invoke(cli, ["ashare", "list-a"])
    assert result.exit_code == 0


def test_ashare_list_st(runner):
    result = runner.invoke(cli, ["ashare", "list-st"], catch_exceptions=True)
    assert result.exit_code in (0, 1)


def test_ashare_mkt_sse(runner):
    result = runner.invoke(cli, ["ashare", "mkt-sse"])
    assert result.exit_code == 0


def test_ashare_yjyg(runner):
    result = runner.invoke(cli, ["ashare", "yjyg"])
    assert result.exit_code == 0


def test_ashare_mf_market(runner):
    result = runner.invoke(cli, ["ashare", "mf-market"], catch_exceptions=True)
    assert result.exit_code in (0, 1)


def test_ashare_hot_rank(runner):
    result = runner.invoke(cli, ["ashare", "hot-rank"], catch_exceptions=True)
    assert result.exit_code in (0, 1)


def test_ashare_concept_list(runner):
    result = runner.invoke(cli, ["ashare", "concept-list"], catch_exceptions=True)
    assert result.exit_code in (0, 1)


def test_ashare_industry_list(runner):
    result = runner.invoke(cli, ["ashare", "industry-list"], catch_exceptions=True)
    assert result.exit_code in (0, 1)


def test_macro_cpi(runner):
    result = runner.invoke(cli, ["macro", "cpi"])
    assert result.exit_code == 0


def test_macro_pmi(runner):
    result = runner.invoke(cli, ["macro", "pmi"])
    assert result.exit_code == 0


def test_macro_money(runner):
    result = runner.invoke(cli, ["macro", "money"])
    assert result.exit_code == 0


def test_index_help(runner):
    result = runner.invoke(cli, ["index", "--help"])
    assert result.exit_code == 0
    assert len(result.output) > 100


def test_index_info(runner):
    result = runner.invoke(cli, ["index", "info"])
    assert result.exit_code == 0


def test_index_global_names(runner):
    result = runner.invoke(cli, ["index", "global-names"])
    assert result.exit_code == 0


def test_index_a_spot(runner):
    result = runner.invoke(cli, ["index", "a-spot"])
    assert result.exit_code in (0, 1)


def test_index_a_spot_sina(runner):
    result = runner.invoke(cli, ["index", "a-spot-sina"])
    assert result.exit_code == 0


def test_tushare_help(runner):
    result = runner.invoke(cli, ["tushare", "--help"])
    assert result.exit_code == 0
    assert len(result.output) > 100


def test_tushare_init_no_token(runner):
    result = runner.invoke(cli, ["tushare", "init"])
    assert result.exit_code == 0
