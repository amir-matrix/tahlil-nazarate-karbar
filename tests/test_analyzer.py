import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyzer import analyze_review, normalize


def test_normalize_arabic_letters_and_digits():
    assert normalize("كيفيت ۱۲۳") == "کیفیت 123"


def test_positive_review():
    result = analyze_review("کیفیت پارچه عالی بود و خیلی راضی هستم")
    assert result.sentiment == "مثبت"
    assert "کیفیت" in result.topics


def test_negative_review():
    result = analyze_review("ارسال خیلی دیر بود و از تاخیر ناراضی هستم")
    assert result.sentiment == "منفی"
    assert "ارسال" in result.topics


def test_multitopic_review():
    result = analyze_review("کیفیت پارچه خوب بود ولی قیمت گرون بود")
    assert "کیفیت" in result.topics
    assert "قیمت" in result.topics


def test_empty_review():
    result = analyze_review(" ")
    assert result.sentiment == "نامشخص"
    assert result.needs_review


def test_ambiguous_review_flagged():
    result = analyze_review("بد نبود")
    assert result.sentiment == "مثبت"
    assert result.needs_review


def test_mixed_sentiment_review():
    result = analyze_review(
        "کیفیت پارچه عالیه و بسته‌بندی هم خیلی خوب بود، ولی ارسال سفارش خیلی دیر انجام شد."
    )
    assert result.sentiment == "ترکیبی"
    assert result.needs_review
    assert "ارسال" in result.topics
    assert "بسته‌بندی" in result.topics


def test_colloquial_suffix_and_high_price():
    result = analyze_review(
        "پارچه بد نبود، ولی انتظار داشتم کیفیتش بهتر باشه. قیمتش هم نسبتاً بالاست."
    )
    assert result.sentiment == "ترکیبی"
    assert "کیفیت" in result.topics
    assert "قیمت" in result.topics
    assert result.needs_review


def test_image_mismatch_topic_and_original_evidence():
    result = analyze_review("رنگش با عکس فرق داره و از خریدم راضی نیستم.")
    assert "مغایرت با تصویر" in result.topics
    assert any("عکس" in item for item in result.evidence)
    assert result.sentiment == "منفی"



def test_non_adjacent_image_mismatch_phrase():
    result = analyze_review(
        "رنگ پارچه با عکسی که در سایت گذاشته بودید کاملاً فرق داره. "
        "کیفیتش هم اصلاً خوب نیست و از خریدم راضی نیستم."
    )
    assert "مغایرت با تصویر" in result.topics



def test_shipping_delay_does_not_imply_purchase_experience():
    result = analyze_review("کیفیت پارچه عالی بود، اما سفارش با تأخیر به دستم رسید.")
    assert "کیفیت" in result.topics
    assert "ارسال" in result.topics
    assert "تجربه خرید" not in result.topics


def test_explicit_order_process_still_maps_to_purchase_experience():
    result = analyze_review("فرآیند ثبت سفارش در سایت ساده بود و پرداخت راحت انجام شد.")
    assert "تجربه خرید" in result.topics



def test_colloquial_positive_and_negative_adjectives_are_detected():
    result = analyze_review("رنگ پارچه خوبه اما کیفیتش ضعیفه.")
    assert result.sentiment == "ترکیبی"


def test_ziibast_and_khoobi_are_positive():
    result = analyze_review("رنگ پارچه زیباست و بافت آن کیفیت خوبی دارد.")
    assert result.sentiment == "مثبت"


def test_mixed_review_with_colloquial_positive_word():
    result = analyze_review("قیمتش بالاست و فروشنده پاسخگو نیست؛ با این حال دوختش عالیه.")
    assert result.sentiment == "ترکیبی"



def test_price_and_value_review_does_not_add_unrelated_topics():
    result = analyze_review("قیمت این پارچه مناسب است و ارزش خرید دارد.")
    assert result.topics == ["قیمت"]


def test_fast_delivery_review_maps_to_shipping_not_packaging():
    result = analyze_review("بسته خیلی سریع و به موقع به دستم رسید.")
    assert "ارسال" in result.topics
    assert "بسته‌بندی" not in result.topics


def test_variety_review_does_not_add_quality_without_quality_evidence():
    result = analyze_review("تنوع رنگ و طرح‌ها زیاد است و انتخاب‌های خوبی دارد.")
    assert result.topics == ["تنوع و موجودی"]
