"""命令行入口。"""

import argparse
import json
import logging
from collections import Counter
from pathlib import Path

from wordfreq.tokenizer import count, top_n, tokenize


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="统计文本文件的词频。")

    # --file 和 --dir 二选一：用互斥组，两个都给或都不给都会自动报错
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", help="要统计的单个文本文件")
    group.add_argument("--dir", help="要统计的文件夹（递归读里面所有 .txt）")

    parser.add_argument("--top", type=int, default=10, help="显示前 N 个（默认 10）")
    parser.add_argument("--min-len", type=int, default=1, help="过滤长度小于 N 的词")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出")
    return parser.parse_args(argv)


def read_text(path: Path) -> str:
    """读文件，兼容 UTF-8 和 GBK。"""
    for enc in ("utf-8", "gbk"):
        try:
            return path.read_text(encoding=enc)
        except FileNotFoundError:
            logging.error("文件不存在：%s", path.resolve())
            raise SystemExit(1)
        except UnicodeDecodeError:
            continue  # 换下一个编码再试
    logging.warning("编码无法确定，用 replace 处理：%s", path.name)
    return path.read_text(encoding="utf-8", errors="replace")


def collect_files(args: argparse.Namespace) -> tuple[list[Path], str]:
    """返回（文件列表, 用于显示的来源名）。"""
    if args.file:
        p = Path(args.file)
        return [p], p.name

    folder = Path(args.dir)
    if not folder.is_dir():
        logging.error("不是文件夹：%s", folder.resolve())
        raise SystemExit(1)

    files = sorted(folder.rglob("*.txt"))
    if not files:
        logging.error("文件夹里没有 .txt 文件：%s", folder.resolve())
        raise SystemExit(1)
    return files, f"{folder.name}/（{len(files)} 个文件）"


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = parse_args(argv)

    files, source = collect_files(args)

    total: Counter = Counter()
    total_words = 0
    for f in files:
        words = tokenize(read_text(f), args.min_len)
        total_words += len(words)
        total.update(count(words))

    if total_words == 0:
        logging.warning("没有统计到任何词")
        return

    items = top_n(total, args.top)

    if args.json:
        payload = {"source": source, "total": total_words, "top": items}
        print(json.dumps(payload, ensure_ascii=False))
        return

    print(f"来源：{source}")
    print(f"总词数：{total_words} ｜ 不同词：{len(total)}\n")
    print(f"{'word':<12}count")
    for word, n in items:
        print(f"{word:<12}{n}")


if __name__ == "__main__":
    main()
