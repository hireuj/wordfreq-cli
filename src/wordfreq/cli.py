"""命令行入口。"""

import argparse
import json
import logging
from pathlib import Path

from wordfreq.tokenizer import count, top_n, tokenize


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="统计文本文件的词频。")
    parser.add_argument("--file", required=True, help="要统计的文本文件路径")
    parser.add_argument("--top", type=int, default=10, help="显示前 N 个（默认 10）")
    parser.add_argument("--min-len", type=int, default=1, help="过滤长度小于 N 的词")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出")
    return parser.parse_args(argv)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        logging.error("文件不存在：%s", path.resolve())
        raise SystemExit(1)


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = parse_args(argv)

    path = Path(args.file)
    words = tokenize(read_text(path), args.min_len)

    if not words:
        logging.warning("没有统计到任何词")
        return

    freq = count(words)
    items = top_n(freq, args.top)

    if args.json:
        print(json.dumps({"total": len(words), "top": items}, ensure_ascii=False))
        return

    print(f"文件：{path.name}")
    print(f"总词数：{len(words)} ｜ 不同词：{len(freq)}\n")
    print(f"{'word':<12}count")
    for word, n in items:
        print(f"{word:<12}{n}")


if __name__ == "__main__":
    main()
