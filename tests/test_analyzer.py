import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from analyzer import analyze_review, normalize

def test_normalize_arabic_letters_and_digits():
 assert normalize("كيفيت ۱۲۳")=="کیفیت 123"

def test_positive_review():
 r=analyze_review("کیفیت پارچه عالی بود و خیلی راضی هستم")
 assert r.sentiment=="مثبت" and "کیفیت" in r.topics

def test_negative_review():
 r=analyze_review("ارسال خیلی دیر بود و از تاخیر ناراضی هستم")
 assert r.sentiment=="منفی" and "ارسال" in r.topics

def test_multitopic_review():
 r=analyze_review("کیفیت پارچه خوب بود ولی قیمت گرون بود")
 assert "کیفیت" in r.topics and "قیمت" in r.topics

def test_empty_review():
 r=analyze_review(" ")
 assert r.sentiment=="نامشخص" and r.needs_review

def test_ambiguous_review_flagged():
 assert analyze_review("بد نبود").needs_review
