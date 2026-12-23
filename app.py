import pandas as pd
import streamlit as st
from analyzer import analyze_review

st.set_page_config(page_title="تحلیلگر نظرات کاربران", page_icon="💬", layout="wide")
st.markdown("""<style>html,body,[class*="css"]{direction:rtl;text-align:right}[data-testid="stAppViewContainer"]{direction:rtl}[data-testid="stMarkdownContainer"]{text-align:right}</style>""", unsafe_allow_html=True)
st.title("💬 تحلیلگر نظرات کاربران")
st.caption("نسخه محلی و قاعده‌محور — بدون API و بدون ارسال متن به سرویس بیرونی")
st.info("این ابزار از واژه‌نامه و قواعد قابل‌مشاهده استفاده می‌کند. خروجی پیشنهاد تحلیلی است و موارد مبهم باید بازبینی شوند.")
single,batch,guide=st.tabs(["تحلیل یک نظر","تحلیل گروهی","راهنما و محدودیت‌ها"])

def show_result(text):
 r=analyze_review(text)
 a,b,c=st.columns(3)
 a.metric("احساس",r.sentiment); b.metric("اطمینان",r.confidence); c.metric("نیازمند بازبینی","بله" if r.needs_review else "خیر")
 st.write("**موضوع‌ها:**","، ".join(r.topics))
 st.write("**شواهد:**","، ".join(r.evidence) if r.evidence else "شاهد واژگانی مشخصی پیدا نشد.")
 st.write("**توضیح:**",r.explanation)
 with st.expander("خروجی ساختاریافته"): st.json(r.to_dict())

with single:
 review=st.text_area("متن نظر",height=150,placeholder="مثلاً: کیفیت پارچه عالی بود ولی بسته دیر به دستم رسید.")
 if st.button("تحلیل نظر",type="primary"):
  if review.strip(): show_result(review)
  else: st.warning("ابتدا متن نظر را وارد کنید.")
with batch:
 st.write("هر نظر را در یک سطر وارد کنید یا CSV دارای ستون review بارگذاری کنید.")
 upload=st.file_uploader("فایل CSV",type=["csv"])
 pasted=st.text_area("نظرات (هر خط یک نظر)",height=160)
 if st.button("تحلیل همه نظرات",type="primary"):
  reviews=[]
  if upload:
   try:
    df=pd.read_csv(upload)
    if "review" not in df.columns: st.error("CSV باید ستون review داشته باشد.")
    else: reviews=df["review"].fillna("").astype(str).tolist()
   except Exception as e: st.error(f"خواندن فایل ناموفق بود: {e}")
  else: reviews=[x.strip() for x in pasted.splitlines() if x.strip()]
  if reviews:
   rows=[]
   for i,x in enumerate(reviews,1):
    r=analyze_review(x)
    rows.append({"شماره":i,"متن نظر":x,"احساس":r.sentiment,"موضوع‌ها":"، ".join(r.topics),"شواهد":"، ".join(r.evidence),"اطمینان":r.confidence,"بازبینی":"بله" if r.needs_review else "خیر"})
   out=pd.DataFrame(rows)
   st.success(f"{len(out)} نظر تحلیل شد.")
   st.dataframe(out,use_container_width=True,hide_index=True)
   st.subheader("توزیع احساس‌ها"); st.bar_chart(out["احساس"].value_counts())
   st.download_button("دانلود CSV",out.to_csv(index=False).encode("utf-8-sig"),"review_analysis.csv","text/csv")
  else: st.warning("متن یا فایل معتبر وارد کنید.")
with guide:
 st.subheader("روش کار")
 st.markdown("- یکسان‌سازی حروف و ارقام فارسی و عربی\n- امتیازدهی با واژه‌نامه احساس\n- تشخیص چندموضوعی با کلیدواژه‌ها\n- استخراج عبارت‌های منطبق به‌عنوان شاهد")
 st.subheader("محدودیت‌ها")
 st.markdown("- کنایه، طعنه، غلط املایی و نفی پیچیده ممکن است اشتباه تشخیص داده شوند.\n- واژه‌های خارج از واژه‌نامه ممکن است شناسایی نشوند.\n- سطح اطمینان فعلی ابتکاری است و احتمال آماری کالیبره‌شده نیست.\n- نتایج باید با داده برچسب‌خورده و بازبینی انسانی ارزیابی شوند.")
