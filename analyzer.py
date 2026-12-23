"""Rule-based Persian review analyzer. No network calls or external model APIs."""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any

_TRANSLATION = str.maketrans({
    "ي": "ی", "ى": "ی", "ك": "ک", "ۀ": "ه", "ة": "ه", "ؤ": "و",
    "إ": "ا", "أ": "ا", "ٱ": "ا", "ـ": "",
    "۰": "0", "۱": "1", "۲": "2", "۳": "3", "۴": "4",
    "۵": "5", "۶": "6", "۷": "7", "۸": "8", "۹": "9",
})
_DIACRITICS = re.compile(r"[\u064B-\u065F\u0670]")
_TOKEN = re.compile(r"[آ-یa-zA-Z0-9]+")
_SPACE = re.compile(r"\s+")

# Possessive and common plural suffixes attached to Persian nouns/adjectives.
_SUFFIXES = ("هایی", "های", "شان", "شون", "مان", "مون", "تان", "تون", "اش", "ش")


def normalize(text: str) -> str:
    text = str(text or "").translate(_TRANSLATION)
    text = _DIACRITICS.sub("", text).replace("\u200c", " ")
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    text = _SPACE.sub(" ", text).strip().lower()
    # Normalize common colloquial copula spellings for phrase matching.
    text = re.sub(r"\b(بالاست|گرونست|گرونه|خوبه|عالیه|ضعیفه|زیباست)\b", lambda m: {
        "بالاست": "بالا است", "گرونست": "گرون است", "گرونه": "گرون است",
        "خوبه": "خوب است", "عالیه": "عالی است", "ضعیفه": "ضعیف است",
        "زیباست": "زیبا است",
    }[m.group(1)], text)
    return text


def _canonical_token(token: str) -> str:
    token = normalize(token)
    for suffix in _SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= 3:
            return token[:-len(suffix)]
    return token


def _canonical_tokens(text: str) -> list[str]:
    return [_canonical_token(token) for token in _TOKEN.findall(normalize(text))]


def _token_spans(raw: str) -> list[tuple[str, int, int]]:
    return [(_canonical_token(match.group()), match.start(), match.end())
            for match in _TOKEN.finditer(raw)]


def _find_matches(raw: str, phrase: str) -> list[str]:
    """Find a phrase with suffix-tolerant matching; return original text spans."""
    source = _token_spans(raw)
    target = _canonical_tokens(phrase)
    if not target:
        return []
    found = []
    for start in range(len(source) - len(target) + 1):
        if [item[0] for item in source[start:start + len(target)]] == target:
            first, last = source[start], source[start + len(target) - 1]
            found.append(raw[first[1]:last[2]])
    return found


SENTIMENT_TERMS = {
    "positive": {
        "بد نبود": 1, "عالی": 2, "فوق العاده": 3, "خیلی خوب": 2,
        "خوب": 1, "خوبی": 1, "راضی": 2, "دوست داشتم": 2, "با کیفیت": 2,
        "کیفیت عالی": 3, "تمیز": 1, "زیبا": 1, "قشنگ": 1, "سریع": 1,
        "به موقع": 1, "ممنون": 1, "متشکرم": 1, "پیشنهاد میکنم": 2,
        "ارزش خرید": 2, "عالی بود": 3, "خوشم اومد": 2, "خوب بود": 2,
    },
    "negative": {
        "افتضاح": 3, "خیلی بد": 2, "بد": 1, "ضعیف": 2, "ناراضی": 2,
        "پشیمان": 2, "پشیمون": 2, "بی کیفیت": 3, "کیفیت پایین": 2,
        "خراب": 2, "معیوب": 2, "دیر": 1, "تاخیر": 2, "گران": 1,
        "گرون": 1, "گران قیمت": 2, "قیمت بالا": 2, "قیمت بالاست": 2,
        "بالا است": 1, "پاسخگو نیست": 2, "جواب نداد": 2,
        "راضی نیستم": 2, "نمیخرم": 2, "نمی خرم": 2,
        "اصلا خوب نیست": 3, "اصلا راضی نیستم": 3, "کلافه": 1,
    },
}
NEGATIONS = {"نه", "نیست", "نیستم", "نیستی", "نیستند", "نشد", "نبود",
             "ندارد", "نداشتم", "نکرد", "نکردند"}
INTENSIFIERS = {"خیلی": 1.5, "واقعا": 1.5, "بسیار": 1.7, "اصلا": 1.5, "کاملا": 1.3}

TOPICS = {
    "کیفیت": ["کیفیت", "جنس", "دوخت", "رنگدهی", "آبرفت",
              "ضخامت", "نازک", "ضخیم", "خراب", "معیوب", "بافت"],
    "مغایرت با تصویر": ["با عکس فرق", "با تصویر فرق", "مطابق عکس نیست",
                       "مثل عکس نیست", "با عکس مطابقت ندارد"],
    "قیمت": ["قیمت", "گرون", "گران", "ارزون", "ارزان", "تخفیف", "قسط",
             "اقساط", "ارزش خرید", "هزینه"],
    "ارسال": ["ارسال", "پست", "پیک", "مرسوله", "تحویل", "تاخیر", "تأخیر", "دیر رسید", "به دستم رسید"],
    "پشتیبانی": ["پشتیبانی", "پاسخگو", "پاسخ", "فروشنده", "برخورد",
                 "راهنمایی", "پیگیری", "تماس", "دایرکت"],
    "بسته‌بندی": ["بسته بندی", "کارتن", "پاکت", "ضربه"],
    "تنوع و موجودی": ["تنوع", "رنگبندی", "رنگ بندی", "موجود", "ناموجود",
                      "موجودی", "طرح", "مدل", "انتخاب"],
    "تجربه خرید": ["سایت", "پرداخت", "درگاه", "ثبت سفارش",
                   "فرآیند خرید", "خرید آسان", "خرید سخت", "مرجوع", "تعویض"],
}


@dataclass
class Analysis:
    sentiment: str
    sentiment_score: float
    topics: list[str]
    evidence: list[str]
    confidence: str
    needs_review: bool
    explanation: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _sentiment_components(raw: str) -> tuple[float, float]:
    tokens = _canonical_tokens(raw)
    positive = negative = 0.0

    for polarity, lexicon in SENTIMENT_TERMS.items():
        for phrase, weight in lexicon.items():
            target = _canonical_tokens(phrase)
            if not target:
                continue
            for start in range(len(tokens) - len(target) + 1):
                if tokens[start:start + len(target)] != target:
                    continue
                # "بد نبود" is a fixed mild-positive expression, not a negative "بد".
                if phrase == "بد" and tokens[start:start + 2] == ["بد", "نبود"]:
                    continue
                before = tokens[max(0, start - 3):start]
                after = tokens[start + len(target):start + len(target) + 2]
                negated = any(word in NEGATIONS or word.startswith("نمی") for word in before + after)
                intensity = 1.0
                if before:
                    intensity = INTENSIFIERS.get(before[-1], 1.0)
                value = weight * intensity
                if negated:
                    polarity_value = "negative" if polarity == "positive" else "positive"
                else:
                    polarity_value = polarity
                if polarity_value == "positive":
                    positive += value
                else:
                    negative += value

    # Contextual rules: dissatisfaction with unmet expectations and expensive price.
    if "انتظار" in tokens and "بهتر" in tokens:
        negative += 1.5
    if "قیمت" in tokens and any(word in tokens for word in ("بالا", "گرون", "گران")):
        negative += 1.5
    return positive, negative


def _image_mismatch_evidence(raw: str) -> list[str]:
    """Detect non-adjacent expressions saying the item differs from its photo."""
    text = normalize(raw)
    patterns = [
        r"(?:با\s+)?(?:عکس|عکسی|تصویر|تصویری)\s+.{0,100}?\s+فرق\s+(?:داره|داشت|می\s+کنه|می\s+کند)",
        r"\bفرق\s+(?:داره|داشت|می\s+کنه|می\s+کند)\b.{0,60}?\b(?:عکس|تصویر)",
        r"مطابق\s+(?:عکس|تصویر)\s+نیست",
        r"مثل\s+(?:عکس|تصویر)\s+نیست",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            # Return the matching phrase from normalized text as an auditable clue.
            return [match.group(0)]
    return []


def analyze_review(review: str) -> Analysis:
    raw = str(review or "").strip()
    if not normalize(raw):
        return Analysis("نامشخص", 0.0, [], [], "پایین", True, "متن خالی است.")

    positive, negative = _sentiment_components(raw)
    score = positive - negative
    is_mixed = positive >= 1 and negative >= 1
    if is_mixed:
        sentiment = "ترکیبی"
    elif score >= 1:
        sentiment = "مثبت"
    elif score <= -1:
        sentiment = "منفی"
    else:
        sentiment = "خنثی"

    topics: list[str] = []
    evidence: list[str] = []
    for topic, terms in TOPICS.items():
        hits = []
        for term in terms:
            hits.extend(_find_matches(raw, term))
        if topic == "مغایرت با تصویر":
            hits.extend(_image_mismatch_evidence(raw))
        if hits:
            topics.append(topic)
            evidence.extend(hits[:2])
    evidence = list(dict.fromkeys(evidence))

    token_count = len(_canonical_tokens(raw))
    magnitude = positive + negative
    confidence = "بالا" if magnitude >= 4 and topics else "متوسط" if magnitude >= 1 or topics else "پایین"
    ambiguous = "بد نبود" in normalize(raw) or is_mixed
    needs_review = (token_count < 3 or (magnitude == 0 and not topics)
                    or confidence == "پایین" or sentiment == "خنثی" or ambiguous)

    explanation = (
        f"امتیاز واژگانی احساس: {score:g} (مثبت: {positive:g}، منفی: {negative:g}). "
        + ("نشانه‌های مثبت و منفی هم‌زمان شناسایی شدند. "
           if is_mixed else "")
        + ("موضوعی با کلیدواژه‌های تعریف‌شده پیدا نشد."
           if not topics else "موضوع‌ها با تطبیق کلیدواژه شناسایی شدند.")
    )
    if needs_review:
        explanation += " بازبینی انسانی پیشنهاد می‌شود."
    return Analysis(sentiment, score, topics or ["سایر"], evidence,
                    confidence, needs_review, explanation)


def analyze_many(reviews: list[str]) -> list[dict[str, Any]]:
    return [analyze_review(item).to_dict() for item in reviews]
