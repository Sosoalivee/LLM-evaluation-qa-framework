"""Shared text helpers: tokenizer, light stemmer, token-level F1."""
import re
from collections import Counter

STOPWORDS = set(
    """a an the is are was were be been am do does did can could will would should may might must shall
    of to in on at by for with from as and or but if then so than that this these those it its i you he she we they me my
    your our their what which who whom whose when where why how much many long about into over after before up down out off
    any some there here have has had not no yes""".split()
)


def tokenize(text: str):
    return re.findall(r"[a-z0-9]+", text.lower())


def stem(token: str) -> str:
    if token.isdigit():
        return token
    if len(token) > 3 and token.endswith("s"):
        token = token[:-1]
    return token[:5]


def content_tokens(text: str):
    return [stem(t) for t in tokenize(text) if t not in STOPWORDS and (len(t) > 1 or t.isdigit())]


def sentences(text: str):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def token_f1(prediction: str, reference: str) -> float:
    p, r = Counter(content_tokens(prediction)), Counter(content_tokens(reference))
    if not p or not r:
        return 0.0
    overlap = sum((p & r).values())
    if overlap == 0:
        return 0.0
    precision, recall = overlap / sum(p.values()), overlap / sum(r.values())
    return 2 * precision * recall / (precision + recall)
