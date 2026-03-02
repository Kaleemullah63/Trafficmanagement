import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from groq import Groq
import time

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="AI Traffic Congestion Predictor",
    layout="wide"
)

# =========================
# API KEY (ADD YOUR KEY)
# =========================
GROQ_API_KEY = "API_KEY"

# =========================
# CUSTOM CSS (Modern UI)
# =========================
st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #e0f2ff, #ede7ff);
}
.main {
    padding: 2rem;
}
.card {
    background: white;
    padding: 20px;
    border-radius: 18px;
    box-shadow: 0px 8px 20px rgba(0,0,0,0.08);
    margin-bottom: 20px;
}
h1, h2, h3 {
    color: #333333;
}
</style>
""", unsafe_allow_html=True)

# =========================
# HELPER FUNCTIONS
# =========================
def calculate_congestion(location, time_type, weather, cars, bikes, buses):
    base_score = cars * 1.0 + bikes * 0.5 + buses * 2.5

    location_weight = {
        "Downtown": 1.4,
        "Highway": 1.2,
        "Residential": 1.0,
        "School Zone": 1.3,
        "IT Park": 1.2
    }

    time_weight = 1.5 if time_type == "Peak" else 1.0
    weather_weight = {
        "Clear": 1.0,
        "Rainy": 1.3,
        "Foggy": 1.4
    }

    final_score = (
        base_score *
        location_weight[location] *
        time_weight *
        weather_weight[weather]
    )

    return final_score


def classify_congestion(score):
    if score < 120:
        return "Low", "🟢", 5, 30
    elif score < 220:
        return "Medium", "🟠", 15, 45
    else:
        return "High", "🔴", 30, 60


def get_ai_suggestions(summary_text):
    try:
        client = Groq(api_key=GROQ_API_KEY)

        response = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[
                {
                    "role": "user",
                    "content": summary_text
                }
            ]
        )

        return response.choices[0].message.content

    except Exception:
        return "⚠️ AI service unavailable. Please check your API key or try again later."


# =========================
# UI HEADER
# =========================
st.title("🚦 AI Traffic Congestion Prediction System")
st.write("Predict traffic congestion and get AI-powered smart city suggestions.")

# =========================
# INPUT CARD
# =========================
st.markdown('<div class="card">', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    location = st.selectbox(
        "📍 Location",
        ["Downtown", "Highway", "Residential", "School Zone", "IT Park"]
    )

    time_type = st.radio(
        "⏰ Time",
        ["Peak", "Non-Peak"]
    )

    weather = st.selectbox(
        "🌦 Weather",
        ["Clear", "Rainy", "Foggy"]
    )

with col2:
    cars = st.slider("🚗 Number of Cars", 0, 200, 60)
    bikes = st.slider("🏍 Number of Bikes", 0, 200, 40)
    buses = st.slider("🚌 Number of Buses / Trucks", 0, 100, 20)

st.markdown('</div>', unsafe_allow_html=True)

# =========================
# PREDICTION BUTTON
# =========================
if st.button("🔍 Predict Traffic"):
    with st.spinner("Analyzing traffic conditions..."):
        time.sleep(1)

        score = calculate_congestion(
            location, time_type, weather, cars, bikes, buses
        )

        level, icon, delay, signal_time = classify_congestion(score)

        # =========================
        # RESULTS CARD
        # =========================
        st.markdown('<div class="card">', unsafe_allow_html=True)

        st.subheader(f"{icon} Congestion Level: {level}")
        st.write(f"⏳ Estimated Delay: **{delay} minutes**")
        st.write(f"🚦 Suggested Signal Timing: **{signal_time} seconds**")

        st.markdown('</div>', unsafe_allow_html=True)

        # =========================
        # VEHICLE BAR CHART
        # =========================
        vehicle_df = pd.DataFrame({
            "Vehicle Type": ["Cars", "Bikes", "Buses"],
            "Count": [cars, bikes, buses]
        })

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📊 Vehicle Distribution")
        st.bar_chart(vehicle_df.set_index("Vehicle Type"))
        st.markdown('</div>', unsafe_allow_html=True)

        # =========================
        # AI SUGGESTIONS
        # =========================
        summary = f"""
        Location: {location}
        Time: {time_type}
        Weather: {weather}
        Vehicles:
        Cars: {cars}
        Bikes: {bikes}
        Buses/Trucks: {buses}
        Congestion Level: {level}
        Estimated Delay: {delay} minutes
        """

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("🤖 AI Traffic & Urban Planning Suggestions")
        ai_response = get_ai_suggestions(summary)
        st.write(ai_response)
        st.markdown('</div>', unsafe_allow_html=True)
