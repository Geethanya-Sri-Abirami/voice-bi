import streamlit as st
import plotly.express as px
import pandas as pd
import tempfile
import base64

from utils.data_loader import load_data
from analytics.query_engine import QueryEngine
from ai.query_parser import parse_query
from ai.insight_generator import generate_insight

from streamlit_mic_recorder import mic_recorder
from speech.speech_to_text import transcribe_audio
from speech.text_to_speech import generate_audio
from ai.recommendation_generator import generate_recommendation
from ai.report_generator import generate_report
from utils.pdf_generator import create_pdf
from analytics.forecast_engine import forecast_sales
from ai.forecast_report_generator import generate_forecast_report
# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="Voice BI Assistant",
    page_icon="🎤",
    layout="wide"
)

# =====================================
# SESSION STATE
# =====================================

if "history" not in st.session_state:
    st.session_state.history = []
if "last_query" not in st.session_state:
    st.session_state.last_query = ""

if "last_spoken" not in st.session_state:
    st.session_state.last_spoken = ""

# =====================================
# AUDIO AUTOPLAY
# =====================================

def autoplay_audio(file_path):
    with open(file_path, "rb") as f:
        data = f.read()

    b64 = base64.b64encode(data).decode()

    md = f"""
    <audio autoplay>
        <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
    </audio>
    """

    st.markdown(
        md,
        unsafe_allow_html=True
    )

# =====================================
# LOAD DATA
# =====================================

df = load_data()
engine = QueryEngine(df)

# =====================================
# HEADER
# =====================================

st.title("🎤 Voice BI Assistant")

st.markdown(
    """
    Talk to your Global Superstore data using natural language.
    """
)

# =====================================
# KPI CARDS
# =====================================

total_sales = float(df["Sales"].sum())
total_profit = float(df["Profit"].sum())
total_orders = len(df)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "💰 Total Sales",
        f"${total_sales:,.0f}"
    )

with col2:
    st.metric(
        "📈 Total Profit",
        f"${total_profit:,.0f}"
    )

with col3:
    st.metric(
        "🛒 Orders",
        f"{total_orders:,}"
    )

# =====================================
# SIDEBAR
# =====================================

st.sidebar.header("📊 Dashboard Status")

st.sidebar.success("AI Parser: Online")
st.sidebar.success("Voice Recognition: Active")
st.sidebar.success("Dataset: Global Superstore")

st.sidebar.metric(
    "Total Sales",
    f"${total_sales:,.2f}"
)

st.sidebar.metric(
    "Total Profit",
    f"${total_profit:,.2f}"
)

# =====================================
# QUERY HISTORY
# =====================================

st.sidebar.subheader("💬 Recent Queries")

for item in reversed(st.session_state.history[-5:]):
    st.sidebar.write(
        f"• {item['query']}"
    )

# =====================================
# SAMPLE QUERIES
# =====================================

st.subheader("💬 Try Asking")

st.markdown("""
* Show total sales in 2014
* Show total profit in 2014
* Show monthly sales trend for 2014
* Show category sales in 2014
* Show region sales in 2014
* Show top products in 2014
* Which category had highest sales in 2014?
* Summarize 2014
* Summarize 2014
* What should management focus on in 2014
* Generate report for 2014
* Predict sales for next year
""")


# =====================================
# VOICE INPUT
# =====================================

st.subheader("🎙 Voice Query")

voice_query = ""

audio = mic_recorder(
    start_prompt="🎤 Start Recording",
    stop_prompt="⏹ Stop Recording",
    key="voice"
)

if audio:
    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".wav"
        ) as temp_audio:
            temp_audio.write(audio["bytes"])
            audio_path = temp_audio.name

        voice_query = transcribe_audio(audio_path)

        st.success(
            f"You said: {voice_query}"
        )

    except Exception as e:
        st.error(
            f"Speech Recognition Error: {str(e)}"
        )

# Voice has priority

# =====================================
# SELECT QUERY
# =====================================
user_query = voice_query
# =====================================
# AUTO PROCESS QUERY
# =====================================

if user_query:

    try:

        # Prevent duplicate execution
        if user_query == st.session_state.last_query:
            st.stop()

        st.session_state.last_query = user_query

        parsed_query = parse_query(user_query)
        

        result = engine.execute(parsed_query)
        operation = parsed_query.get("operation")

        st.subheader("📈 Result")

        st.session_state.history.append({
            "query": user_query,
            "result": str(result)
        })

        # =====================================
        # SUM
        # =====================================

        if operation == "sum":

            numeric_result = float(result)

            answer = (
                f"The result is "
                f"{numeric_result:,.2f} dollars."
            )

            st.success(answer)

            insight = generate_insight(
                user_query,
                numeric_result
            )

            st.subheader("💡 AI Insight")
            st.info(insight)

            full_response = answer + " " + insight

            if full_response != st.session_state.last_spoken:

                audio_file = generate_audio(
                    full_response
                )

                autoplay_audio(audio_file)

                st.session_state.last_spoken = (
                    full_response
                )

        # =====================================
        # TREND
        # =====================================

        elif operation == "trend":

            if isinstance(result, pd.DataFrame):

                result["Sales"] = pd.to_numeric(
                    result["Sales"],
                    errors="coerce"
                )

                fig = px.line(
                    result,
                    x="Month",
                    y="Sales",
                    markers=True,
                    title="Monthly Sales Trend"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                peak_month = result.loc[
                    result["Sales"].idxmax()
                ]

                trend_text = (
                    f"Highest sales occurred in "
                    f"{peak_month['Month']} "
                    f"with sales of "
                    f"{float(peak_month['Sales']):,.2f} dollars."
                )

                st.success(trend_text)

                insight = generate_insight(
                    user_query,
                    result.to_string()
                )

                st.subheader("💡 AI Insight")
                st.info(insight)

                full_response = (
                    trend_text + " " + insight
                )

                if full_response != st.session_state.last_spoken:

                    audio_file = generate_audio(
                        full_response
                    )

                    autoplay_audio(audio_file)

                    st.session_state.last_spoken = (
                        full_response
                    )

        # =====================================
        # HIGHEST CATEGORY
        # =====================================

        elif operation == "highest":

            if isinstance(result, pd.DataFrame):

                st.dataframe(
                    result,
                    use_container_width=True
                )

                category = result.iloc[0]["Category"]
                sales = float(
                    result.iloc[0]["Sales"]
                )

                category_text = (
                    f"The highest performing category "
                    f"is {category} with sales of "
                    f"{sales:,.2f} dollars."
                )

                st.success(category_text)

                insight = generate_insight(
                    user_query,
                    result.to_string()
                )

                st.subheader("💡 AI Insight")
                st.info(insight)

                full_response = (
                    category_text + " " + insight
                )

                if full_response != st.session_state.last_spoken:

                    audio_file = generate_audio(
                        full_response
                    )

                    autoplay_audio(audio_file)

                    st.session_state.last_spoken = (
                        full_response
                    )
                        # =====================================
        # DISTRIBUTION ANALYSIS
        # =====================================

        elif operation == "distribution":

            st.dataframe(
                result,
                use_container_width=True
            )

            dimension = parsed_query.get(
                "dimension"
            )

            # Category Distribution
            if dimension == "category":

                tab1, tab2 = st.tabs(
                    ["📊 Bar Chart", "🥧 Pie Chart"]
                )

                with tab1:

                    fig = px.bar(
                        result,
                        x="Category",
                        y="Sales",
                        color="Category",
                        title="Sales by Category"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                with tab2:

                    fig = px.pie(
                        result,
                        names="Category",
                        values="Sales",
                        title="Category Sales Share"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

            # Region Distribution
            elif dimension == "region":

                fig = px.bar(
                    result,
                    x="Region",
                    y="Sales",
                    color="Region",
                    title="Region-wise Sales"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            insight = generate_insight(
                user_query,
                result.to_string()
            )

            st.subheader("💡 AI Insight")
            st.info(insight)

            if insight != st.session_state.last_spoken:

                audio_file = generate_audio(
                    insight
                )

                autoplay_audio(
                    audio_file
                )

                st.session_state.last_spoken = (
                    insight
                )
                # =====================================
        # TOP PRODUCTS
        # =====================================

        elif operation == "top_products":

            st.dataframe(
                result,
                use_container_width=True
            )

            fig = px.bar(
                result,
                x="Sales",
                y="Product Name",
                orientation="h",
                title="Top 10 Products by Sales"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            insight = generate_insight(
                user_query,
                result.to_string()
            )

            st.subheader("💡 AI Insight")
            st.info(insight)

            if insight != st.session_state.last_spoken:

                audio_file = generate_audio(
                    insight
                )

                autoplay_audio(
                    audio_file
                )

                st.session_state.last_spoken = (
                    insight
                )
        # =====================================
        # SUMMARY
        # =====================================

        elif operation == "summary":

            st.json(result)

            insight = generate_insight(
                user_query,
                str(result)
            )

            st.subheader(
                "📋 Executive Summary"
            )

            st.info(insight)

            if insight != st.session_state.last_spoken:

                audio_file = generate_audio(
                    insight
                )

                autoplay_audio(audio_file)

                st.session_state.last_spoken = (
                    insight
                )
        elif operation == "recommendation":

            st.subheader(
                "🎯 AI Business Recommendation"
            )

            recommendation = (
                generate_recommendation(result)
            )

            st.success(
                recommendation
            )

            if recommendation != st.session_state.last_spoken:

                audio_file = generate_audio(
                    recommendation
                )

                autoplay_audio(
                    audio_file
                )

                st.session_state.last_spoken = (
                    recommendation
                )
        elif operation == "report":

            st.subheader(
                "📋 AI Business Report"
            )

            report = generate_report(
                result
            )

            st.markdown(report)

            if report != st.session_state.last_spoken:

                audio_file = generate_audio(
                    report[:500]
                )

                autoplay_audio(
                    audio_file
                )

                st.session_state.last_spoken = report
            pdf_path = create_pdf(
                report
            )

            with open(
                pdf_path,
                "rb"
            ) as file:

                st.download_button(
                    "📥 Download Report",
                    file,
                    file_name="Business_Report.pdf",
                    mime="application/pdf"
                )
                # =====================================
        # FORECAST
        # =====================================

        elif operation == "forecast":

            st.subheader(
                "🔮 Sales Forecast"
            )

            fig = px.line(
                result["history"],
                x="Year",
                y="Sales",
                title="Historical Sales Trend"
            )

            fig.add_scatter(
                x=[result["year"]],
                y=[result["prediction"]],
                mode="markers",
                name="Forecast"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            forecast_text = (
                f"Predicted sales for "
                f"{result['year']} "
                f"are approximately "
                f"${result['prediction']:,.2f}."
            )

            forecast_report = generate_forecast_report(
                result
            )

            st.markdown(
                forecast_report
            )
            if forecast_text != st.session_state.last_spoken:

                audio_file = generate_audio(
                    forecast_text
                )

                autoplay_audio(
                    audio_file
                )

                st.session_state.last_spoken = (
                    forecast_text
                )
    except Exception as e:

        st.error(
            f"Error: {str(e)}"
        )