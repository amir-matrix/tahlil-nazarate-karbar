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
      --ink:#17263d; --muted:#718096; --teal:#087f78; --teal-dark:#075e63;
      --line:#e6ebf1; --surface:#ffffff; --canvas:#f3f6fa;
    }
    html, body, [class*="css"], button, input, textarea {
      font-family:Tahoma,"Segoe UI",sans-serif !important; direction:rtl;
    }
    [data-testid="stAppViewContainer"] { direction:rtl; background:var(--canvas); }
    [data-testid="stHeader"] { background:rgba(243,246,250,.86); }
    [data-testid="stMarkdownContainer"], [data-testid="stText"],
    [data-testid="stMetric"], label, .stAlert { text-align:right; }
    .block-container { max-width:1320px; padding:2rem 2.4rem 4rem; }
    h1,h2,h3,h4 { color:var(--ink); letter-spacing:-.3px; }
    h1 { font-weight:850 !important; }
    h2,h3 { font-weight:800 !important; }
    p,li { line-height:1.95; }
    [data-testid="stSidebar"] {
      background:linear-gradient(180deg,#101d32 0%,#142b43 58%,#0d3940 100%);
      border-left:1px solid rgba(255,255,255,.07);
    }
    [data-testid="stSidebar"] * { color:#edf5fb !important; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { color:#edf5fb; }
    [data-testid="stSidebar"] hr { border-color:rgba(255,255,255,.14); }
    [data-testid="stTabs"] { margin-top:1.35rem; }
    [data-testid="stTabs"] [role="tablist"] {
      gap:8px; border-bottom:1px solid var(--line);
    }
    [data-testid="stTabs"] button {
      font-weight:750; padding:12px 18px; border-radius:12px 12px 0 0;
    }
    [data-testid="stTabs"] [aria-selected="true"] {
      color:var(--teal) !important; border-bottom-color:var(--teal) !important;
    }
    [data-testid="stBaseButton-primary"] {
      background:linear-gradient(115deg,#087f78,#126b83);
      border:0; border-radius:13px; min-height:3.15rem;
      font-weight:800; box-shadow:0 8px 20px rgba(8,127,120,.2);
      transition:transform .18s ease,box-shadow .18s ease;
    }
    [data-testid="stBaseButton-primary"]:hover {
      box-shadow:0 11px 25px rgba(8,127,120,.27); transform:translateY(-1px);
    }
    [data-testid="stBaseButton-secondary"], [data-testid="stDownloadButton"] button {
      border-radius:12px; font-weight:700;
    }
    [data-testid="stTextArea"] textarea {
      border:1px solid #dce4ed; border-radius:14px; background:#fff;
      line-height:2; padding:14px 16px; transition:border-color .2s,box-shadow .2s;
    }
    [data-testid="stTextArea"] textarea:focus {
      border-color:#0c9489; box-shadow:0 0 0 3px rgba(12,148,137,.11);
    }
    [data-testid="stFileUploader"] {
      border:1px dashed #b8c8d7; border-radius:15px; background:#fbfcfe;
      padding:12px;
    }
    [data-testid="stMetric"] {
      background:linear-gradient(160deg,#fff,#fbfdff);
      border:1px solid var(--line); padding:18px 20px;
      border-radius:17px; box-shadow:0 5px 18px rgba(23,38,61,.045);
    }
    [data-testid="stMetricLabel"] { color:#718096; font-weight:650; }
    [data-testid="stMetricValue"] { color:var(--ink); font-weight:850; }
    [data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:14px; overflow:hidden; }
    [data-testid="stAlert"] { border-radius:13px; }
    [data-testid="stExpander"] {
      border:1px solid var(--line); border-radius:14px; background:#fff;
    }
    .hero {
      position:relative; overflow:hidden; isolation:isolate;
      background:linear-gradient(118deg,#101f36 0%,#173c56 52%,#087f78 100%);
      color:white; border-radius:26px; padding:36px 38px;
      margin:0 0 18px; box-shadow:0 18px 42px rgba(16,39,61,.16);
    }
    .hero:before,.hero:after {
      content:""; position:absolute; z-index:-1; border-radius:50%;
      border:1px solid rgba(255,255,255,.12);
    }
    .hero:before { width:310px;height:310px;left:-95px;top:-170px;box-shadow:0 0 0 28px rgba(255,255,255,.025),0 0 0 58px rgba(255,255,255,.02); }
    .hero:after { width:150px;height:150px;left:170px;bottom:-110px;background:rgba(255,255,255,.045); }
    .hero h1 { color:#fff !important; font-size:2.15rem; margin:5px 0 10px; line-height:1.5; }
    .hero p { color:#dcebf0; margin:0; max-width:760px; font-size:1rem; line-height:2; }
    .hero-kicker {
      display:inline-block; color:#b8f0e5; font-size:.74rem; font-weight:800;
      letter-spacing:1.2px; padding:6px 11px; border:1px solid rgba(184,240,229,.25);
      border-radius:999px; background:rgba(255,255,255,.07);
    }
    .section-card {
      background:var(--surface); border:1px solid var(--line); border-radius:19px;
      padding:22px 24px; margin:14px 0;
      box-shadow:0 7px 22px rgba(23,38,61,.035);
    }
    .section-label { color:var(--muted); font-size:.82rem; font-weight:750; margin-bottom:10px; }
    .chip-list { display:flex; flex-wrap:wrap; align-items:center; gap:9px; direction:rtl; margin:7px 0 17px; }
    .chip {
      display:inline-flex; align-items:center; background:#eef4f8; color:#28445a;
      border:1px solid #dce7ef; border-radius:999px; padding:7px 14px;
      margin:0; font-size:.84rem; line-height:1.65; white-space:normal; font-weight:650;
    }
    .evidence-chip { background:#edf8f3; color:#23694f; border-color:#d6eee2; }
    .result-head { display:flex; align-items:center; justify-content:space-between; gap:14px; }
    .status { display:inline-flex; align-items:center; border-radius:999px; padding:7px 15px; font-size:.88rem; font-weight:800; }
    .status-positive { background:#e4f6ed; color:#18734b; }
    .status-negative { background:#fff0ed; color:#b54736; }
    .status-mixed { background:#fff5df; color:#946200; }
    .status-neutral { background:#edf1f5; color:#58677a; }
    .small-note { color:var(--muted); font-size:.82rem; line-height:1.95; }
    .sidebar-brand { font-size:1.18rem; font-weight:850; margin:10px 0 5px; }
    .sidebar-caption { color:#b8c9d9 !important; font-size:.79rem; line-height:2; }
    .sidebar-rule { border-top:1px solid rgba(255,255,255,.13); margin:20px 0; }
    footer { visibility:hidden; }
    @media (max-width:800px) {
      .block-container { padding:1rem 1rem 2rem; }
      .hero { padding:25px 22px; border-radius:20px; }
      .hero h1 { font-size:1.65rem; }
      .section-card { padding:17px; }
    }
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
