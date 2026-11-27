"""tokenizer 的测试。"""

from collections import Counter

from wordfreq.tokenizer import count, tokenize, top_n


def test_tokenize_basic():
    assert tokenize("Hello world") == ["hello", "world"]


def test_tokenize_lowercase():
    assert tokenize("PYTHON Python python") == ["python", "python", "python"]


def test_tokenize_punctuation_is_dropped():
    # 标点不该变成词
    assert tokenize("hi, there!") == ["hi", "there"]


def test_tokenize_min_len():
    assert tokenize("a bb ccc", min_len=2) == ["bb", "ccc"]


def test_tokenize_empty():
    assert tokenize("") == []


def test_count():
    freq = count(["a", "b", "a"])
    assert freq == Counter({"a": 2, "b": 1})


def test_top_n_order():
    freq = Counter({"a": 1, "b": 3, "c": 3})
    # 次数降序；同频按字典序升序
    assert top_n(freq, 2) == [("b", 3), ("c", 3)]
