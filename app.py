from __future__ import annotations

import html
import pandas as pd
import streamlit as st

from analyzer import analyze_review

st.set_page_config(
    page_title="تحلیلگر نظرات کاربران",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Visual system ----------
st.markdown(
    """
    <style>
    :root {
      --ink: #17243b;
      --muted: #718096;
      --teal: #0f8b83;
      --teal-soft: #e7f6f3;
      --line: #e5ebf2;
      --surface: #ffffff;
      --canvas: #f5f7fb;
    }
    html, body, [class*="css"], button, input, textarea {
      font-family: Tahoma, 'Segoe UI', sans-serif !important;
      direction: rtl;
    }
    [data-testid="stAppViewContainer"] { direction: rtl; background: var(--canvas); }
    [data-testid="stHeader"] { background: rgba(245,247,251,.88); }
    [data-testid="stMarkdownContainer"], [data-testid="stText"],
    [data-testid="stMetric"], label, .stAlert { text-align: right; }
    [data-testid="stSidebar"] { background: #101d32; }
    [data-testid="stSidebar"] * { color: #edf4fb !important; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { color: #edf4fb; }
    .block-container { max-width: 1220px; padding-top: 2rem; padding-bottom: 3rem; }
    h1, h2, h3 { color: var(--ink); letter-spacing: -.35px; }
    h1 { font-weight: 800 !important; }
    [data-testid="stTabs"] button { font-weight: 700; }
    [data-testid="stTabs"] [aria-selected="true"] { color: var(--teal) !important; }
    [data-testid="stBaseButton-primary"] {
      background: linear-gradient(135deg, #0f8b83, #176d86);
      border: 0; border-radius: 12px; min-height: 3rem;
      font-weight: 700; box-shadow: 0 7px 18px rgba(15,139,131,.18);
    }
    [data-testid="stBaseButton-secondary"] { border-radius: 11px; }
    [data-testid="stTextArea"] textarea, [data-testid="stFileUploader"] {
      border-radius: 13px;
    }
    [data-testid="stMetric"] {
      background: white; border: 1px solid var(--line);
      padding: 16px 18px; border-radius: 15px;
      box-shadow: 0 3px 12px rgba(23,36,59,.035);
    }
    [data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 12px; }
    .hero {
      background: linear-gradient(115deg, #12243e 0%, #174b61 58%, #0f8b83 100%);
      color: white; border-radius: 22px; padding: 30px 32px;
      margin: 0 0 22px 0; box-shadow: 0 12px 30px rgba(20,48,72,.13);
    }
    .hero h1 { color: white !important; font-size: 2rem; margin: 0 0 8px 0; }
    .hero p { color: #d9e9f0; margin: 0; font-size: .98rem; line-height: 1.9; }
    .hero-kicker { color: #a9e5dc; font-size: .78rem; font-weight: 700; margin-bottom: 9px; }
    .section-card {
      background: white; border: 1px solid var(--line); border-radius: 17px;
      padding: 19px 21px; margin: 12px 0;
    }
    .section-label { color: var(--muted); font-size: .82rem; font-weight: 600; margin-bottom: 8px; }
    .chip-list {
      display: flex; flex-wrap: wrap; align-items: center;
      gap: 8px; direction: rtl; margin: 5px 0 13px;
    }
    .chip {
      display: inline-flex; align-items: center; background: #edf4f8; color: #28445a;
      border: 1px solid #dce8ef; border-radius: 999px;
      padding: 7px 13px; margin: 0; font-size: .84rem; line-height: 1.6;
      white-space: normal;
    }
    .evidence-chip { background: #f1f7f4; color: #246b55; border-color: #dcefe5; }
    .result-head { display:flex; align-items:center; justify-content:space-between; gap:12px; }
    .status {
      display:inline-block; border-radius:999px; padding:6px 13px;
      font-size:.85rem; font-weight:700;
    }
    .status-positive { background:#e4f6ed; color:#18734b; }
    .status-negative { background:#fff0ed; color:#b54736; }
    .status-mixed { background:#fff5df; color:#946200; }
    .status-neutral { background:#edf1f5; color:#58677a; }
    .small-note { color:var(--muted); font-size:.82rem; line-height:1.9; }
    .sidebar-brand { font-size:1.15rem; font-weight:800; margin:8px 0 2px; }
    .sidebar-caption { color:#a9bbce !important; font-size:.78rem; line-height:1.8; }
    .sidebar-rule { border-top:1px solid #304057; margin:18px 0; }
    footer { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown('<div class="sidebar-brand">💬 تحلیلگر نظرات</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-caption">ابزار محلی برای استخراج احساس، موضوع و شاهد از بازخورد کاربران</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-rule"></div>', unsafe_allow_html=True)
    st.markdown("**درباره این نسخه**")
    st.markdown(
        '<div class="sidebar-caption">تحلیل با پایتون و قواعد واژگانی انجام می‌شود. '
        'متن نظر برای تحلیل به API یا سرویس هوش مصنوعی بیرونی ارسال نمی‌شود.</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="sidebar-rule"></div>', unsafe_allow_html=True)
    st.markdown("**راهنمای سریع**")
    st.markdown(
        '<div class="sidebar-caption">۱. متن نظر را وارد کنید.<br>۲. تحلیل را اجرا کنید.<br>'
        '۳. احساس، موضوع‌ها و شواهد را بررسی کنید.<br>۴. موارد علامت‌گذاری‌شده را انسانی بازبینی کنید.</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="sidebar-rule"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-caption">نسخه آزمایشی دانشگاهی · تحلیل قاعده‌محور فارسی</div>', unsafe_allow_html=True)

# ---------- Header ----------
st.markdown(
    """
    <div class="hero">
      <div class="hero-kicker">PERSIAN REVIEW INSIGHTS · نسخه محلی</div>
      <h1>تحلیلگر نظرات کاربران</h1>
      <p>از متن بازخورد تا بینش قابل بررسی؛ احساسات را تشخیص بده، موضوع‌ها را پیدا کن
      و شواهد متنی هر تحلیل را ببین.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="small-note">🔒 حریم خصوصی: این نسخه بدون API کار می‌کند و متن‌ها را به سرویس بیرونی ارسال نمی‌کند. '
    'خروجی‌ها قاعده‌محورند و جایگزین قضاوت انسانی نیستند.</div>',
    unsafe_allow_html=True,
)

single_tab, batch_tab, guide_tab = st.tabs(
    ["✦ تحلیل یک نظر", "▦ تحلیل گروهی", "ⓘ راهنما و روش کار"]
)


def render_result(review: str) -> None:
    result = analyze_review(review)
    sentiment_class = {
        "مثبت": "status-positive",
        "منفی": "status-negative",
        "ترکیبی": "status-mixed",
        "خنثی": "status-neutral",
    }.get(result.sentiment, "status-neutral")

    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown(
        f'<div class="result-head"><div><div class="section-label">نتیجه تحلیل احساس</div>'
        f'<span class="status {sentiment_class}">{html.escape(result.sentiment)}</span></div>'
        f'<div style="text-align:left"><div class="section-label">امتیاز واژگانی</div>'
        f'<strong style="font-size:1.35rem;color:#17243b">{result.sentiment_score:g}</strong></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3)
    m1.metric("میزان اطمینان", result.confidence)
    m2.metric("نیازمند بازبینی", "بله" if result.needs_review else "خیر")
    m3.metric("تعداد موضوع‌های شناسایی‌شده", len(result.topics))

    topic_html = "".join(
        f'<span class="chip">{html.escape(topic)}</span>' for topic in result.topics
    )
    evidence_html = "".join(
        f'<span class="chip evidence-chip">{html.escape(item)}</span>' for item in result.evidence
    ) or '<span class="small-note">شاهد واژگانی مشخصی پیدا نشد.</span>'

    st.markdown(
        f'<div class="section-card"><div class="section-label">موضوع‌های شناسایی‌شده</div>'
        f'<div class="chip-list">{topic_html}</div>'
        f'<div class="section-label">شواهد استخراج‌شده از متن اصلی</div>'
        f'<div class="chip-list">{evidence_html}</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("**توضیح تحلیل**")
    st.write(result.explanation)
    if result.needs_review:
        st.warning("این نظر بهتر است پیش از استفاده در گزارش یا تصمیم‌گیری، توسط انسان بازبینی شود.")
    with st.expander("مشاهده خروجی ساختاریافته (JSON)"):
        st.json(result.to_dict())


with single_tab:
    st.markdown("### تحلیل بازخورد")
    st.caption("متن یک نظر را وارد کنید تا احساس، موضوع‌ها و شواهد آن استخراج شود.")
    with st.form("single_review_form"):
        review_text = st.text_area(
            "متن نظر کاربر",
            height=155,
            placeholder="مثلاً: کیفیت پارچه عالی بود، اما سفارش با تأخیر به دستم رسید...",
            label_visibility="visible",
        )
        submitted = st.form_submit_button("تحلیل نظر  ←", type="primary", use_container_width=True)
    if submitted:
        if review_text.strip():
            render_result(review_text.strip())
        else:
            st.warning("برای شروع، متن یک نظر را وارد کنید.")


with batch_tab:
    st.markdown("### تحلیل چند نظر به‌صورت هم‌زمان")
    st.caption("هر نظر را در یک خط بنویسید یا فایل CSV دارای ستون review بارگذاری کنید.")
    uploaded_file = st.file_uploader("بارگذاری فایل CSV", type=["csv"], help="نام ستون متن نظرات باید review باشد.")
    pasted_reviews = st.text_area(
        "یا متن نظرات را اینجا وارد کنید (هر نظر در یک خط)",
        height=165,
        placeholder="کیفیت محصول عالی بود.\nارسال سفارش خیلی دیر انجام شد.\nقیمت نسبت به کیفیت مناسب است.",
    )
    run_batch = st.button("تحلیل همه نظرات", type="primary", use_container_width=True)

    if run_batch:
        reviews: list[str] = []
        if uploaded_file is not None:
            try:
                data = pd.read_csv(uploaded_file)
                if "review" not in data.columns:
                    st.error("فایل CSV باید ستونی با نام دقیق review داشته باشد.")
                else:
                    reviews = data["review"].fillna("").astype(str).tolist()
            except Exception as exc:
                st.error(f"خواندن فایل ناموفق بود: {exc}")
        else:
            reviews = [line.strip() for line in pasted_reviews.splitlines() if line.strip()]

        reviews = [item for item in reviews if item.strip()]
        if reviews:
            records = []
            for index, item in enumerate(reviews, start=1):
                result = analyze_review(item)
                records.append(
                    {
                        "شماره": index,
                        "متن نظر": item,
                        "احساس": result.sentiment,
                        "موضوع‌ها": "، ".join(result.topics),
                        "شواهد": "، ".join(result.evidence),
                        "اطمینان": result.confidence,
                        "نیازمند بازبینی": "بله" if result.needs_review else "خیر",
                    }
                )
            output = pd.DataFrame(records)
            st.success(f"{len(output)} نظر با موفقیت پردازش شد.")
            c1, c2, c3 = st.columns(3)
            c1.metric("تعداد نظرات", len(output))
            c2.metric("نیازمند بازبینی", int((output["نیازمند بازبینی"] == "بله").sum()))
            c3.metric("احساس‌های شناسایی‌شده", output["احساس"].nunique())

            st.markdown("#### جدول نتایج")
            st.dataframe(output, use_container_width=True, hide_index=True)
            st.markdown("#### توزیع احساس‌ها")
            distribution = output["احساس"].value_counts().rename_axis("احساس").to_frame("تعداد")
            st.bar_chart(distribution, use_container_width=True)
            st.download_button(
                "دانلود نتایج به‌صورت CSV",
                data=output.to_csv(index=False).encode("utf-8-sig"),
                file_name="review_analysis.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.warning("لطفاً متن نظر یا یک فایل CSV معتبر وارد کنید.")


with guide_tab:
    st.markdown("### این ابزار چگونه کار می‌کند؟")
    left, right = st.columns(2)
    with left:
        st.markdown(
            '<div class="section-card"><h4>مراحل تحلیل</h4>'
            '<p>۱. یکسان‌سازی حروف فارسی و عربی و ارقام</p>'
            '<p>۲. شناسایی نشانه‌های مثبت و منفی با واژه‌نامه</p>'
            '<p>۳. تشخیص چندموضوعی با کلیدواژه‌ها</p>'
            '<p>۴. استخراج عبارت‌های منطبق به‌عنوان شاهد</p>'
            '<p>۵. تعیین سطح اطمینان ابتکاری و نیاز به بازبینی</p></div>',
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            '<div class="section-card"><h4>خروجی‌ها چه معنایی دارند؟</h4>'
            '<p><b>احساس:</b> مثبت، منفی، ترکیبی، خنثی یا نامشخص</p>'
            '<p><b>موضوع:</b> حوزه‌ای که نظر درباره آن صحبت می‌کند</p>'
            '<p><b>شاهد:</b> بخشی از متن اصلی که به شناسایی کمک کرده است</p>'
            '<p><b>اطمینان:</b> شاخصی ابتکاری بر اساس قواعد فعلی، نه احتمال آماری</p>'
            '<p><b>بازبینی:</b> علامت‌گذاری نظرهای مبهم یا ترکیبی</p></div>',
            unsafe_allow_html=True,
        )
    st.markdown("### محدودیت‌ها و ملاحظات")
    st.markdown(
        "- این نسخه یک تحلیلگر قاعده‌محور است، نه مدل یادگیری عمیق یا مدل زبانی بزرگ.\n"
        "- کنایه، طعنه، غلط املایی، نفی پیچیده و واژه‌های خارج از واژه‌نامه ممکن است درست تشخیص داده نشوند.\n"
        "- سطح اطمینان فعلی کالیبره آماری نشده و نباید به‌عنوان احتمال صحت تفسیر شود.\n"
        "- برای ارزیابی علمی، از مجموعه آزمون برچسب‌خورده و بازبینی انسانی استفاده کنید.\n"
        "- داده‌های خصوصی یا هویتی را در نسخه عمومی پروژه وارد نکنید."
    )

st.markdown(
    '<div style="text-align:center;color:#8a98a9;font-size:.78rem;padding-top:28px">'
    'تحلیلگر نظرات کاربران · پروژه آزمایشگاه هوش مصنوعی · نسخه محلی</div>',
    unsafe_allow_html=True,
)
