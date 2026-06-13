"""API 数据聚合 - 统一接口调用多个数据源"""

import importlib
from typing import Any, Dict, List, Optional
import pandas as pd

from ..utils.output import console
from . import ashare, macro, web, index as index_mod, tushare as tushare_mod, mcp_client as mcp_mod, news as news_mod


REGISTRY: Dict[str, dict] = {}


def register(name: str, module, description: str = ""):
    """注册数据源"""
    REGISTRY[name] = {"module": module, "description": description}


register("ashare", ashare, "A股市场数据")
register("macro", macro, "宏观经济数据")
register("web", web, "通用 Web 抓取")
register("index", index_mod, "指数数据")
register("tushare", tushare_mod, "Tushare Pro 数据")
register("tushare-mcp", mcp_mod, "Tushare MCP 数据")
register("news", news_mod, "新闻数据")


def list_sources() -> pd.DataFrame:
    """列出所有可用数据源及其函数"""
    import inspect
    rows = []
    EXCLUDED = {"pd", "ak", "BeautifulSoup", "List", "Dict", "Optional",
                "load_config", "retry", "session"}
    for src_name, src_info in REGISTRY.items():
        mod = src_info["module"]
        for attr_name in dir(mod):
            if attr_name.startswith("_") or attr_name in EXCLUDED:
                continue
            obj = getattr(mod, attr_name)
            if inspect.isfunction(obj) or inspect.isbuiltin(obj):
                rows.append({
                    "数据源": src_name,
                    "函数": attr_name,
                    "说明": src_info["description"],
                })
    return pd.DataFrame(rows)


def call(source: str, func_name: str, **kwargs) -> Any:
    """调用指定数据源的函数"""
    if source not in REGISTRY:
        console.print(f"[red]未知数据源: {source}")
        console.print(f"可用: {', '.join(REGISTRY.keys())}")
        return None
    mod = REGISTRY[source]["module"]
    func = getattr(mod, func_name, None)
    if func is None:
        console.print(f"[red]{source} 中无函数: {func_name}")
        return None
    try:
        return func(**kwargs)
    except Exception as e:
        console.print(f"[red]调用失败 {source}.{func_name}: {e}")
        return None


def search(query: str, source: str = None) -> pd.DataFrame:
    """搜索数据源函数（模糊匹配）"""
    results = []
    targets = [REGISTRY[s] for s in REGISTRY] if source is None else \
              [REGISTRY[source]] if source in REGISTRY else []
    for src_info in targets:
        mod = src_info["module"]
        for attr_name in dir(mod):
            if query.lower() in attr_name.lower():
                func = getattr(mod, attr_name)
                if callable(func):
                    import inspect
                    sig = str(inspect.signature(func))
                    doc = (func.__doc__ or "").strip().split("\n")[0] if func.__doc__ else ""
                    results.append({
                        "名称": attr_name,
                        "签名": sig,
                        "说明": doc,
                    })
    return pd.DataFrame(results)
