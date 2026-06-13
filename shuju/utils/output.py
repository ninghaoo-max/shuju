import json
import csv
import sys
import os
import pandas as pd
from pathlib import Path
from rich.console import Console
from rich.table import Table

# Suppress tqdm progress bars in subprocess/agent context (stays clean for agents)
os.environ.setdefault("TQDM_DISABLE", "1")

# Safe console: never crash on encoding errors (critical for subprocess/agent usage)
# When piped (not a tty), disable colors to avoid GBK UnicodeEncodeError on Windows
console = Console(no_color=not sys.stdout.isatty(), highlight=False)


def display(df, title=None):
    if df is None or df.empty:
        console.print("[yellow]无数据[/]")
        return
    table = Table(title=title, show_lines=True)
    for col in df.columns:
        table.add_column(str(col))
    for _, row in df.iterrows():
        table.add_row(*[str(v) if v is not None else "" for v in row])
    console.print(table)


def save(df, filepath, fmt="csv"):
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "csv":
        df.to_csv(path, index=False, encoding="utf-8-sig")
    elif fmt == "json":
        data = json.loads(df.to_json(orient="records", force_ascii=False))
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    elif fmt == "excel":
        df.to_excel(path, index=False)
    elif fmt == "parquet":
        df.to_parquet(path, index=False)
    else:
        raise ValueError(f"不支持格式: {fmt}")
    console.print(f"[green]V 已保存 {path}[/]")


def ensure_df(data, label="数据"):
    if data is None:
        console.print(f"[red]X {label} 获取失败[/]")
        return None
    if isinstance(data, pd.DataFrame):
        if data.empty:
            console.print(f"[yellow]! {label} 为空[/]")
            return None
        return data
    if isinstance(data, list):
        if not data:
            console.print(f"[yellow]! {label} 为空[/]")
            return None
        return pd.DataFrame(data)
    console.print(f"[red]X {label} 格式不支持: {type(data)}[/]")
    return None
