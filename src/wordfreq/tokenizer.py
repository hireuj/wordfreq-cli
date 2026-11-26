"""分词与词频统计。"""

import re
from collections import Counter

EN_WORD = re.compile(r"[A-Za-z']+")
ZH_CHAR = re.compile(r"[\u4e00-\u9fff]")


def tokenize(text: str, min_len: int = 1) -> list[str]:
    """把文本切成词列表，过滤掉过短的词。"""
    words = EN_WORD.findall(text.lower()) + ZH_CHAR.findall(text)
    return [w for w in words if len(w) >= min_len]


def top_n(freq: Counter, n: int) -> list[tuple[str, int]]:
    """按次数降序、同频按字典序，取前 n 个。"""
    return sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:n]


def count(words: list[str]) -> Counter:
    return Counter(words)
