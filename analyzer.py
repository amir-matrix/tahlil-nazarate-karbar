"""Rule-based Persian review analyzer. No network calls or external model APIs."""
from __future__ import annotations
import re
from dataclasses import dataclass, asdict
from typing import Any

_TRANSLATION = str.maketrans({"ي":"ی","ى":"ی","ك":"ک","ۀ":"ه","ة":"ه","ؤ":"و","إ":"ا","أ":"ا","ٱ":"ا","ـ":"","۰":"0","۱":"1","۲":"2","۳":"3","۴":"4","۵":"5","۶":"6","۷":"7","۸":"8","۹":"9"})
_DIACRITICS = re.compile(r"[\u064B-\u065F\u0670]")
_SPACE = re.compile(r"\s+")
_TOKEN = re.compile(r"[آ-یa-zA-Z0-9]+")

def normalize(text: str) -> str:
    text = str(text or "").translate(_TRANSLATION)
    text = _DIACRITICS.sub("", text).replace("\u200c", " ")
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return _SPACE.sub(" ", text).strip().lower()

SENTIMENT_TERMS = {
 "positive": {"عالی":2,"فوق العاده":3,"خیلی خوب":2,"خوب":1,"راضی":2,"دوست داشتم":2,"با کیفیت":2,"کیفیت عالی":3,"تمیز":1,"زیبا":1,"قشنگ":1,"سریع":1,"به موقع":1,"ممنون":1,"متشکرم":1,"پیشنهاد میکنم":2,"ارزش خرید":2,"عالی بود":3,"خوشم اومد":2,"خوب بود":2},
 "negative": {"افتضاح":3,"خیلی بد":2,"بد":1,"ضعیف":2,"ناراضی":2,"پشیمان":2,"پشیمون":2,"بی کیفیت":3,"کیفیت پایین":2,"خراب":2,"معیوب":2,"دیر":1,"تاخیر":2,"گران":1,"گرون":1,"گرونه":1,"گران قیمت":2,"پاسخگو نیست":2,"جواب نداد":2,"راضی نیستم":2,"نمیخرم":2,"نمی خرم":2,"اصلا خوب نیست":3,"اصلا راضی نیستم":3,"کلافه":1}
}
NEGATIONS = {"نه","نیست","نیستم","نیستی","نیستند","نشد","نبود","ندارد","نداشتم","نکرد","نکردند"}
INTENSIFIERS = {"خیلی":1.5,"واقعا":1.5,"بسیار":1.7,"اصلا":1.5,"کاملا":1.3}
TOPICS = {
 "کیفیت":["کیفیت","جنس","پارچه","دوخت","رنگ","رنگدهی","آبرفت","ضخامت","نازک","ضخیم","خراب","معیوب","بافت"],
 "قیمت":["قیمت","گرون","گران","ارزون","ارزان","تخفیف","قسط","اقساط","ارزش خرید","هزینه"],
 "ارسال":["ارسال","پست","پیک","مرسوله","تحویل","تاخیر","تأخیر","دیر رسید"],
 "پشتیبانی":["پشتیبانی","پاسخگو","پاسخ","فروشنده","برخورد","راهنمایی","پیگیری","تماس","دایرکت"],
 "بسته‌بندی":["بسته بندی","کارتن","پاکت","ضربه","بسته"],
 "تنوع و موجودی":["تنوع","رنگبندی","رنگ بندی","موجود","ناموجود","موجودی","طرح","مدل","انتخاب"],
 "تجربه خرید":["سایت","سفارش","خرید","پرداخت","درگاه","ثبت سفارش","مرجوع","تعویض"]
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
 def to_dict(self) -> dict[str, Any]: return asdict(self)

def _contains(text: str, phrase: str) -> bool:
 return f" {phrase} " in f" {text} "

def _sentiment_score(text: str) -> float:
 score = 0.0
 for polarity, lexicon in SENTIMENT_TERMS.items():
  sign = 1 if polarity == "positive" else -1
  for phrase, weight in lexicon.items():
   p = normalize(phrase)
   if not _contains(text,p): continue
   start = text.find(p)
   before = text[:start].split()[-3:]
   after = text[start + len(p):].split()[:2]
   negated_before = any(w in NEGATIONS or w.startswith("نمی") for w in before)
   negated_after = sign > 0 and any(w in NEGATIONS or w.startswith("نمی") for w in after)
   negated = negated_before or negated_after
   intensity = INTENSIFIERS.get(before[-1],1.0) if before else 1.0
   score += sign * weight * intensity * (-1 if negated else 1)
 return score

def analyze_review(review: str) -> Analysis:
 raw = str(review or "").strip()
 text = normalize(raw)
 if not text:
  return Analysis("نامشخص",0.0,[],[],"پایین",True,"متن خالی است.")
 score = _sentiment_score(text)
 sentiment = "مثبت" if score >= 1 else "منفی" if score <= -1 else "خنثی"
 topics, evidence = [], []
 for topic, terms in TOPICS.items():
  hits = [normalize(term) for term in terms if _contains(text,normalize(term))]
  if hits:
   topics.append(topic); evidence.extend(hits[:2])
 evidence = list(dict.fromkeys(evidence))
 tokens = _TOKEN.findall(text)
 confidence = "بالا" if abs(score)>=3 and topics else "متوسط" if abs(score)>=1 or topics else "پایین"
 needs_review = len(tokens)<3 or (score==0 and not topics) or confidence=="پایین" or sentiment=="خنثی"
 explanation = f"امتیاز واژگانی احساس: {score:g}. " + ("موضوعی با کلیدواژه‌های تعریف‌شده پیدا نشد." if not topics else "موضوع‌ها با تطبیق کلیدواژه شناسایی شدند.")
 if needs_review: explanation += " بازبینی انسانی پیشنهاد می‌شود."
 return Analysis(sentiment,score,topics or ["سایر"],evidence,confidence,needs_review,explanation)

def analyze_many(reviews: list[str]) -> list[dict[str, Any]]:
 return [analyze_review(x).to_dict() for x in reviews]
