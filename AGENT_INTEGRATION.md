# 下游 Agent 接入指南

## 安装

```bash
cd E:\A-Stock-Quant\shuju_CIL
pip install -e .
```

验证：`shuju --version` 应输出 `shuju, version 0.1.0`。

## 配置 Token（可选）

仅当需要使用 Tushare 数据源时才需配置：

```bash
shuju config set --tushare-token=你的token
shuju config set --mcp-url=https://api.tushare.pro/mcp/?token=你的token
```

## Agent 调用方式

### 方案一：subprocess 调用（推荐）

```python
import subprocess, sys, json

def shuju(*args, timeout=60):
    """调用 shuju CLI，返回 stdout 文本"""
    r = subprocess.run(
        [sys.executable, "-m", "shuju.cli", *args],
        capture_output=True, text=True, timeout=timeout,
    )
    if r.returncode not in (0, 2):
        raise RuntimeError(r.stdout.strip())
    if r.returncode == 2:
        raise ValueError(r.stdout.strip() or r.stderr.strip())
    return r.stdout

# 获取数据（JSON 格式，适合 agent 解析）
data = shuju("call", "macro", "gdp", "--format", "json")
rows = json.loads(data)

# 列出所有数据源
print(shuju("sources"))
```

### 方案二：直接 Python 调用

```python
from shuju.sources.macro import gdp
from shuju.utils.output import console

df = gdp()
print(df.to_json(orient="records", force_ascii=False))
```

## 退出码契约

| 退出码 | 含义 | 说明 |
|--------|------|------|
| `0` | 成功 | 数据或错误消息在 stdout |
| `2` | 参数错误 | 未知命令/缺少参数，消息在 stderr |
| 其他 | 不产生 | 所有业务错误均返回 0，消息在 stdout |

Agent 不应依赖退出码判断业务错误，而是解析 stdout 内容。

## 数据源总览

| 命令组 | 子命令数 | 数据源 | Token 要求 |
|--------|---------|--------|------------|
| `ashare` | ~120 | AKShare | 无 |
| `macro` | 12 | AKShare | 无 |
| `index` | 18 | AKShare | 无 |
| `news` | 4 | AKShare | 无 |
| `web` | 3 | requests + BeautifulSoup | 无 |
| `tushare` | 32 | Tushare Pro SDK | 需要 token |
| `tushare-mcp` | 3 | Tushare MCP (SSE) | URL 中内嵌 token |

## 输出格式

### JSON（推荐 Agent 使用）

```bash
shuju call ashare stock_list_a --format json
```

### 表格（人类可读）

```bash
shuju macro gdp
shuju ashare list-a
```

### CSV

```bash
shuju call ashare stock_list_a --format csv
```

## 常见用例

### 宏观经济数据

```bash
shuju macro gdp           # GDP
shuju macro cpi           # CPI
shuju macro pmi           # PMI
shuju macro money         # M0/M1/M2
shuju macro shibor        # Shibor 利率
shuju macro fx            # 人民币汇率
```

### A 股数据

```bash
shuju ashare list-a                       # 全 A 股列表
shuju ashare realtime                     # 实时行情
shuju ashare history 000001 -s 20260601   # 历史日线
shuju ashare mf-market                    # 大盘资金流
shuju ashare northflow                    # 北向资金
shuju ashare industry                     # 行业板块行情
shuju ashare zt-pool                      # 涨停股池
shuju ashare valuation                    # A 股估值
```

### 新闻

```bash
shuju news main                           # 财经头条（财新）
shuju news economic                       # 经济日历
```

### Tushare MCP

```bash
shuju tushare-mcp tools                   # 列出所有工具
shuju tushare-mcp tools --search daily    # 搜索工具
shuju tushare-mcp call daily -p ts_code=000001.SZ -p start_date=20260601
```

## 搜索功能

```bash
shuju search gdp              # 在所有数据源中搜索
shuju search daily --source ashare   # 限定数据源
```

## 通用调用接口

```bash
shuju call <数据源名> <函数名> -p 参数名=值 --format json
```

示例：`shuju call macro gdp --format json`

## 稳定性保证

- 所有错误消息在 stdout，stderr 永远为空
- 无 UnicodeEncodeError（所有特殊字符使用 ASCII）
- 无 tqdm 进度条输出
- 无 `input()` 交互式调用
- 无硬编码超时（subprocess 调用方控制 timeout）
