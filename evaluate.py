"""Evaluate the local rule-based analyzer against the project test cases."""
from __future__ import annotations

import csv
from pathlib import Path

from analyzer import analyze_review

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "data" / "test_cases.csv"
OUTPUT = ROOT / "data" / "evaluation_results.csv"


def main() -> None:
    rows = []
    sentiment_correct = 0
    topic_tp = topic_fp = topic_fn = 0

    with INPUT.open("r", encoding="utf-8-sig", newline="") as file:
        cases = list(csv.DictReader(file))

    for case in cases:
        result = analyze_review(case["review"])
        expected_topics = set(filter(None, case["expected_topics"].split(";")))
        actual_topics = set(result.topics) - {"سایر"}

        sentiment_ok = result.sentiment == case["expected_sentiment"]
        sentiment_correct += int(sentiment_ok)
        topic_tp += len(expected_topics & actual_topics)
        topic_fp += len(actual_topics - expected_topics)
        topic_fn += len(expected_topics - actual_topics)

        rows.append({
            "id": case["id"],
            "type": case["type"],
            "review": case["review"],
            "expected_sentiment": case["expected_sentiment"],
            "actual_sentiment": result.sentiment,
            "sentiment_correct": "بله" if sentiment_ok else "خیر",
            "expected_topics": ";".join(sorted(expected_topics)),
            "actual_topics": ";".join(sorted(actual_topics)),
            "topics_correct": "بله" if expected_topics == actual_topics else "خیر",
            "needs_review": "بله" if result.needs_review else "خیر",
        })

    precision = topic_tp / (topic_tp + topic_fp) if topic_tp + topic_fp else 0.0
    recall = topic_tp / (topic_tp + topic_fn) if topic_tp + topic_fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    accuracy = sentiment_correct / len(cases) if cases else 0.0

    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"تعداد نمونه‌ها: {len(cases)}")
    print(f"دقت تشخیص احساس: {sentiment_correct}/{len(cases)} ({accuracy:.1%})")
    print(f"Precision موضوع‌ها: {precision:.1%}")
    print(f"Recall موضوع‌ها: {recall:.1%}")
    print(f"F1 موضوع‌ها: {f1:.1%}")
    print(f"نتایج تفصیلی ذخیره شد: {OUTPUT}")


if __name__ == "__main__":
    main()
