
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from io import BytesIO

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="TrustLens | Trust Analytics",
    page_icon="🔷",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "sample_data.csv"

# ==========================================
# 2. DESIGN AND STYLE
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Vazirmatn', Tahoma, sans-serif;
}

.stApp {
    background-color: #F3F6FB;
    direction: rtl;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

section[data-testid="stSidebar"] {
    background: #101D35;
}

section[data-testid="stSidebar"] * {
    color: white;
}

section[data-testid="stSidebar"] label {
    color: white !important;
}

.hero {
    background: linear-gradient(120deg, #10213F, #1D4E89);
    padding: 32px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 8px 25px rgba(20, 50, 90, 0.12);
}

.hero h1 {
    font-size: 32px;
    font-weight: 800;
    margin: 0;
    color: white;
}

.hero p {
    color: #D7E7FA;
    font-size: 15px;
    margin-top: 12px;
}

.metric-card {
    background: white;
    border: 1px solid #E5EAF2;
    border-radius: 15px;
    padding: 22px;
    box-shadow: 0 4px 15px rgba(30, 50, 80, 0.04);
    min-height: 120px;
}

.metric-label {
    color: #66758A;
    font-size: 14px;
    margin-bottom: 12px;
}

.metric-value {
    color: #173B67;
    font-size: 29px;
    font-weight: 800;
}

.section-title {
    color: #173B67;
    font-size: 21px;
    font-weight: 700;
    margin-top: 28px;
    margin-bottom: 15px;
}

.stButton button {
    border-radius: 9px;
}

div[data-testid="stDataFrame"] {
    background: white;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. RESEARCH VARIABLES
# ==========================================

factor_names = {
    "transparency": "شفافیت",
    "information_quality": "کیفیت اطلاعات",
    "recommendation_fit": "تناسب پیشنهاد با نیاز مشتری",
    "interaction_quality": "کیفیت تعامل",
    "human_likeness": "انسان‌مانندی",
    "privacy": "حریم خصوصی",
    "reliability": "قابلیت اطمینان"
}

factors = list(factor_names.keys())

required_columns = factors + [
    "trust",
    "intention_to_use"
]

variable_names = {
    **factor_names,
    "trust": "اعتماد مشتری",
    "intention_to_use": "قصد استفاده"
}

likert_labels = {
    1: "کاملاً مخالفم",
    2: "مخالفم",
    3: "نه موافقم و نه مخالفم",
    4: "موافقم",
    5: "کاملاً موافقم"
}

chart_template = "plotly_white"


# ==========================================
# 4. DATA VALIDATION FUNCTION
# ==========================================

def validate_data(raw_data):

    missing_columns = [
        col for col in required_columns
        if col not in raw_data.columns
    ]

    if missing_columns:
        raise ValueError(
            "ستون‌های مورد نیاز وجود ندارند: "
            + ", ".join(missing_columns)
        )

    clean_data = raw_data[required_columns].copy()

    for column in required_columns:
        clean_data[column] = pd.to_numeric(
            clean_data[column],
            errors="coerce"
        )

    if clean_data.empty:
        raise ValueError("فایل داده خالی است.")

    if clean_data.isnull().any().any():
        raise ValueError(
            "داده‌ها دارای مقدار خالی یا نامعتبر هستند."
        )

    if not clean_data.apply(
        lambda col: col.between(1, 5).all()
    ).all():
        raise ValueError(
            "تمام مقادیر باید بین ۱ تا ۵ باشند."
        )

    return clean_data


# ==========================================
# 5. SIDEBAR
# ==========================================

st.sidebar.markdown("# 🔷 TrustLens")
st.sidebar.caption("Trust Analytics Platform")
st.sidebar.divider()

page = st.sidebar.radio(
    "بخش‌های سامانه",
    [
        "نمای کلی",
        "تحلیل عوامل اعتماد",
        "مدیریت داده‌ها"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### منبع داده")

uploaded_file = st.sidebar.file_uploader(
    "بارگذاری فایل داده‌های پردازش‌شده (CSV)",
    type=["csv"],
    help="فایل باید دارای ۹ ستون استاندارد TrustLens باشد."
)

st.sidebar.caption(
    "فایل باید شامل ۷ عامل اعتماد، اعتماد مشتری "
    "و قصد استفاده با مقادیر عددی ۱ تا ۵ باشد."
)


# ==========================================
# 6. LOAD AND SAVE DATA PERMANENTLY
# ==========================================

data_source = ""

try:

    if uploaded_file is not None:

        # خواندن فایل انتخاب‌شده
        file_bytes = uploaded_file.getvalue()

        raw_data = pd.read_csv(
            BytesIO(file_bytes),
            encoding="utf-8-sig"
        )

        # اعتبارسنجی قبل از ذخیره
        data = validate_data(raw_data)

        # ذخیره دائمی فقط پس از اعتبارسنجی موفق
        DATA_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        data.to_csv(
            DATA_PATH,
            index=False,
            encoding="utf-8-sig"
        )

        data_source = "فایل بارگذاری‌شده و ذخیره‌شده"

    else:

        if not DATA_PATH.exists():
            st.error(
                "فایل داده پیدا نشد. "
                "لطفاً فایل trustlens_dashboard.csv "
                "را بارگذاری کنید."
            )
            st.stop()

        raw_data = pd.read_csv(
            DATA_PATH,
            encoding="utf-8-sig"
        )

        data = validate_data(raw_data)

        data_source = "داده‌های اصلی پژوهش (ذخیره‌شده)"

except Exception as error:

    st.error(f"خطا در بارگذاری یا اعتبارسنجی داده‌ها: {error}")
    st.stop()


# ==========================================
# 7. DESCRIPTIVE STATISTICS
# ==========================================

response_count = len(data)

factor_means = data[factors].mean()

factor_std = data[factors].std(ddof=1).fillna(0)

trust_average = data["trust"].mean()

intention_average = data["intention_to_use"].mean()

overall_factor_mean = data[factors].mean().mean()

factor_summary = pd.DataFrame({
    "عامل": [
        factor_names[f] for f in factors
    ],
    "میانگین": [
        factor_means[f] for f in factors
    ],
    "انحراف معیار": [
        factor_std[f] for f in factors
    ]
})

factor_summary = factor_summary.sort_values(
    "میانگین",
    ascending=False
).reset_index(drop=True)

factor_summary["رتبه"] = (
    factor_summary["میانگین"]
    .rank(method="min", ascending=False)
    .astype(int)
)

factor_summary["میانگین"] = (
    factor_summary["میانگین"].round(2)
)

factor_summary["انحراف معیار"] = (
    factor_summary["انحراف معیار"].round(2)
)

results = factor_summary[
    ["رتبه", "عامل", "میانگین", "انحراف معیار"]
].copy()


# ==========================================
# 8. CHART STYLE FUNCTION
# ==========================================

def style_chart(fig, height=480):

    fig.update_layout(
        template=chart_template,
        height=height,

        font=dict(
            family="Vazirmatn, Tahoma, sans-serif",
            size=13,
            color="#243247"
        ),

        title=dict(
            x=0.5,
            xanchor="center",
            font=dict(
                family="Vazirmatn",
                size=17,
                color="#172B4D"
            )
        ),

        plot_bgcolor="white",
        paper_bgcolor="white",

        margin=dict(
            l=55,
            r=55,
            t=80,
            b=65
        ),

        hoverlabel=dict(
            font=dict(
                family="Vazirmatn",
                size=13
            ),
            bgcolor="white",
            bordercolor="#DCE3ED"
        ),

        legend=dict(
            font=dict(
                family="Vazirmatn",
                size=12
            )
        ),

        xaxis=dict(
            tickfont=dict(family="Vazirmatn", size=11),
            title_font=dict(family="Vazirmatn", size=13)
        ),

        yaxis=dict(
            tickfont=dict(family="Vazirmatn", size=11),
            title_font=dict(family="Vazirmatn", size=13)
        )
    )

    return fig


# ==========================================
# 9. MAIN HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <h1>TRUSTLENS</h1>
    <p>
    سامانه هوشمند تحلیل و ارزیابی عوامل مؤثر بر اعتماد مشتریان
    به توصیه‌های هوش مصنوعی مولد در تجارت الکترونیک
    </p>
</div>
""", unsafe_allow_html=True)

st.success(
    f"منبع داده فعال: {data_source} | "
    f"تعداد پاسخ‌دهندگان: {response_count}"
)


# ==========================================
# 10. OVERVIEW PAGE
# ==========================================

if page == "نمای کلی":

    st.markdown(
        '<div class="section-title">نمای کلی عملکرد سامانه</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">تعداد پاسخ‌دهندگان</div>
            <div class="metric-value">{response_count}</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">میانگین اعتماد مشتریان</div>
            <div class="metric-value">{trust_average:.2f} / 5</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">تعداد عوامل بررسی‌شده</div>
            <div class="metric-value">{len(factors)}</div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">میانگین قصد استفاده</div>
            <div class="metric-value">{intention_average:.2f} / 5</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">رتبه‌بندی عوامل مؤثر بر اعتماد</div>',
        unsafe_allow_html=True
    )

    chart_data = factor_summary.sort_values(
        "میانگین",
        ascending=True
    )

    fig_bar = px.bar(
        chart_data,
        x="میانگین",
        y="عامل",
        orientation="h",
        text="میانگین",
        color="میانگین",
        color_continuous_scale="Blues",
        title="مقایسه میانگین عوامل اعتماد"
    )

    fig_bar.update_traces(
        texttemplate="%{text:.2f}",
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "میانگین: %{x:.2f} از ۵"
            "<extra></extra>"
        )
    )

    fig_bar.update_layout(
        xaxis=dict(
            title="میانگین امتیاز",
            range=[0, 5],
            dtick=1
        ),
        yaxis=dict(
            title="",
            categoryorder="total ascending"
        ),
        coloraxis_showscale=False
    )

    fig_bar.add_vline(
        x=overall_factor_mean,
        line_dash="dash",
        line_width=2,
        line_color="#E67E22",
        annotation_text=f"میانگین کل: {overall_factor_mean:.2f}",
        annotation_position="top"
    )

    st.plotly_chart(
        style_chart(fig_bar, 500),
        use_container_width=True
    )

    st.markdown(
        '<div class="section-title">خلاصه نتایج آماری</div>',
        unsafe_allow_html=True
    )

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "رتبه‌بندی بر اساس میانگین امتیاز هر عامل انجام شده است."
    )


# ==========================================
# 11. DETAILED ANALYSIS PAGE
# ==========================================

elif page == "تحلیل عوامل اعتماد":

    st.markdown(
        '<div class="section-title">تحلیل تفصیلی عوامل اعتماد</div>',
        unsafe_allow_html=True
    )

    selected_factor = st.selectbox(
        "انتخاب عامل مورد بررسی",
        factors,
        format_func=lambda x: factor_names[x]
    )

    factor_average = data[selected_factor].mean()

    factor_deviation = data[selected_factor].std(ddof=1)

    if pd.isna(factor_deviation):
        factor_deviation = 0

    m1, m2, m3 = st.columns(3)

    with m1:
        st.metric(
            "میانگین عامل انتخاب‌شده",
            f"{factor_average:.2f} از ۵"
        )

    with m2:
        st.metric(
            "انحراف معیار",
            f"{factor_deviation:.2f}"
        )

    with m3:
        st.metric(
            "تعداد پاسخ‌های معتبر",
            response_count
        )

    st.divider()

    # A. RANKING

    st.markdown("### ۱. رتبه‌بندی عوامل اعتماد")

    bar_data = factor_summary.sort_values(
        "میانگین",
        ascending=True
    )

    fig_rank = px.bar(
        bar_data,
        x="میانگین",
        y="عامل",
        orientation="h",
        text="میانگین",
        color="میانگین",
        color_continuous_scale="Blues"
    )

    fig_rank.update_traces(
        texttemplate="%{text:.2f}",
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "میانگین: %{x:.2f}"
            "<extra></extra>"
        )
    )

    fig_rank.update_layout(
        xaxis=dict(
            title="میانگین امتیاز",
            range=[0, 5]
        ),
        yaxis_title="",
        coloraxis_showscale=False
    )

    fig_rank.add_vline(
        x=overall_factor_mean,
        line_dash="dash",
        line_color="#E67E22",
        annotation_text="میانگین کل عوامل"
    )

    st.plotly_chart(
        style_chart(fig_rank, 480),
        use_container_width=True
    )

    # B. STANDARD DEVIATION

    st.markdown("### ۲. میانگین و پراکندگی امتیاز عوامل")

    error_data = factor_summary.copy()

    fig_error = px.bar(
        error_data,
        x="عامل",
        y="میانگین",
        error_y="انحراف معیار",
        text="میانگین",
        color="میانگین",
        color_continuous_scale="Teal"
    )

    fig_error.update_traces(
        texttemplate="%{text:.2f}",
        textposition="outside"
    )

    fig_error.update_layout(
        yaxis=dict(
            title="امتیاز",
            range=[0, 5]
        ),
        xaxis_title="عامل پژوهش",
        coloraxis_showscale=False
    )

    st.plotly_chart(
        style_chart(fig_error, 500),
        use_container_width=True
    )

    st.caption(
        "میله‌های خطا نشان‌دهنده یک انحراف معیار در دو سوی میانگین هستند؛ "
        "این نمودار به‌تنهایی فاصله اطمینان آماری نیست."
    )

    # C. SCATTER PLOT

    st.markdown("### ۳. تحلیل رابطه عوامل با اعتماد مشتریان")

    x_factor = st.selectbox(
        "انتخاب عامل برای بررسی رابطه با اعتماد",
        factors,
        format_func=lambda x: factor_names[x],
        key="scatter_factor"
    )

    scatter_data = data[
        [x_factor, "trust"]
    ].copy()

    try:
        fig_scatter = px.scatter(
            scatter_data,
            x=x_factor,
            y="trust",
            trendline="ols",
            title=(
                f"رابطه {factor_names[x_factor]} "
                "با اعتماد مشتریان"
            ),
            labels={
                x_factor: factor_names[x_factor],
                "trust": "اعتماد مشتری"
            }
        )

    except Exception:
        fig_scatter = px.scatter(
            scatter_data,
            x=x_factor,
            y="trust",
            title="رابطه عامل انتخاب‌شده با اعتماد مشتریان"
        )

    fig_scatter.update_traces(
        marker=dict(
            size=12,
            opacity=0.75,
            line=dict(width=1, color="white")
        )
    )

    fig_scatter.update_layout(
        xaxis=dict(
            title=factor_names[x_factor],
            range=[1, 5]
        ),
        yaxis=dict(
            title="اعتماد مشتری",
            range=[1, 5]
        )
    )

    st.plotly_chart(
        style_chart(fig_scatter, 500),
        use_container_width=True
    )

    # D. CORRELATION MATRIX

    st.markdown("### ۴. ماتریس همبستگی عوامل پژوهش")

    correlation_data = data[required_columns].corr()

    correlation_data.index = [
        variable_names[name]
        for name in correlation_data.index
    ]

    correlation_data.columns = [
        variable_names[name]
        for name in correlation_data.columns
    ]

    fig_corr = px.imshow(
        correlation_data,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto",
        title="ماتریس همبستگی"
    )

    st.plotly_chart(
        style_chart(fig_corr, 650),
        use_container_width=True
    )

    st.caption(
        "ضریب همبستگی پیرسون محاسبه شده است. "
        "همبستگی به‌تنهایی نشان‌دهنده رابطه علّی نیست."
    )

    # E. PIE CHART

    st.markdown("### ۵. توزیع امتیازهای عامل انتخاب‌شده")

    distribution_scores = (
        data[selected_factor]
        .round()
        .clip(1, 5)
        .astype(int)
    )

    distribution = (
        distribution_scores
        .value_counts()
        .reindex([1, 2, 3, 4, 5], fill_value=0)
        .reset_index()
    )

    distribution.columns = [
        "امتیاز",
        "تعداد پاسخ"
    ]

    distribution["گزینه لیکرت"] = (
        distribution["امتیاز"].map(likert_labels)
    )

    fig_pie = px.pie(
        distribution,
        names="گزینه لیکرت",
        values="تعداد پاسخ",
        hole=0.45,
        title=f"توزیع امتیازهای {factor_names[selected_factor]}",
        color_discrete_sequence=px.colors.sequential.Blues_r
    )

    fig_pie.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    st.plotly_chart(
        style_chart(fig_pie, 500),
        use_container_width=True
    )

    st.caption(
        "امتیازهای ترکیبی به نزدیک‌ترین سطح لیکرت گرد شده‌اند؛ "
        "بنابراین این نمودار توزیع دقیق پاسخ گویه‌ها نیست."
    )

    # F. LINE CHART

    st.markdown("### ۶. نمودار خطی مقایسه عوامل اعتماد")

    line_data = factor_summary.sort_values(
        "میانگین",
        ascending=True
    )

    fig_line = px.line(
        line_data,
        x="عامل",
        y="میانگین",
        markers=True,
        text="میانگین",
        title="مقایسه میانگین عوامل مؤثر بر اعتماد"
    )

    fig_line.update_traces(
        line=dict(width=3),
        marker=dict(size=11),
        textposition="top center"
    )

    fig_line.update_layout(
        yaxis=dict(
            title="میانگین امتیاز",
            range=[0, 5]
        ),
        xaxis_title="عوامل پژوهش"
    )

    st.plotly_chart(
        style_chart(fig_line, 480),
        use_container_width=True
    )

    st.caption(
        "این نمودار مقایسه میانگین عوامل است و روند زمانی را نشان نمی‌دهد."
    )

    # G. STACKED LIKERT CHART

    st.markdown("### ۷. نمودار انباشته توزیع پنج سطح لیکرت")

    stacked_rows = []

    for factor in factors:

        rounded_scores = (
            data[factor]
            .round()
            .clip(1, 5)
            .astype(int)
        )

        counts = (
            rounded_scores
            .value_counts()
            .reindex([1, 2, 3, 4, 5], fill_value=0)
        )

        percentages = counts / response_count * 100

        for score in range(1, 6):

            stacked_rows.append({
                "عامل": factor_names[factor],
                "سطح پاسخ": likert_labels[score],
                "درصد": percentages[score]
            })

    stacked_data = pd.DataFrame(stacked_rows)

    fig_stacked = px.bar(
        stacked_data,
        x="درصد",
        y="عامل",
        color="سطح پاسخ",
        orientation="h",
        barmode="stack",
        category_orders={
            "سطح پاسخ": [
                likert_labels[1],
                likert_labels[2],
                likert_labels[3],
                likert_labels[4],
                likert_labels[5]
            ]
        },
        title="توزیع نسبی سطوح پاسخ در عوامل پژوهش",
        color_discrete_sequence=px.colors.sequential.Blues
    )

    fig_stacked.update_layout(
        xaxis=dict(
            title="درصد پاسخ‌ها",
            range=[0, 100]
        ),
        yaxis_title="",
        legend_title="سطح پاسخ"
    )

    st.plotly_chart(
        style_chart(fig_stacked, 550),
        use_container_width=True
    )

    st.caption(
        "امتیازهای ترکیبی گرد شده‌اند. "
        "برای توزیع واقعی گزینه‌های هر گویه باید داده خام گویه‌ها پردازش شود."
    )

    # H. RANKING TABLE

    st.markdown("### ۸. جدول رتبه‌بندی و شاخص‌های توصیفی")

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 12. DATA MANAGEMENT PAGE
# ==========================================

elif page == "مدیریت داده‌ها":

    st.markdown(
        '<div class="section-title">مدیریت و مشاهده داده‌ها</div>',
        unsafe_allow_html=True
    )

    st.caption(f"منبع داده: {data_source}")

    st.markdown("### داده‌های پردازش‌شده")

    st.dataframe(
        data,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### گزارش آماری عوامل")

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="دانلود گزارش تحلیل عوامل",
        data=results.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="TrustLens_Report.csv",
        mime="text/csv"
    )

    st.download_button(
        label="دانلود داده‌های پردازش‌شده",
        data=data.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="TrustLens_Data.csv",
        mime="text/csv"
    )

    st.download_button(
        label="دانلود ماتریس همبستگی",
        data=data[required_columns].corr().to_csv().encode("utf-8-sig"),
        file_name="TrustLens_Correlation.csv",
        mime="text/csv"
    )


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "TrustLens | Research Prototype | "
    "Generative AI Trust Analytics"
)
