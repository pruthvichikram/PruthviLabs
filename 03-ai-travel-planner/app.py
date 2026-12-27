
import os
import json
import requests
import streamlit as st
import plotly.express as px
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

MODEL = "gemini-3.5-flash-lite"

st.set_page_config(
    page_title="Voyage AI | Travel Studio",
    page_icon="✈️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #08111f;
    color: #edf5ff;
}
[data-testid="stSidebar"] {
    background: #101d30;
}
.block-container {
    max-width: 1400px;
    padding-top: 2rem;
}
.hero {
    background: linear-gradient(120deg,#173b57,#102035);
    padding: 35px;
    border-radius: 22px;
    border: 1px solid #294763;
    margin-bottom: 25px;
}
.hero h1 {
    font-size: 42px;
    color: white;
}
.hero p {
    color: #a9c2d9;
}
.metric {
    background: #142940;
    border: 1px solid #294763;
    border-radius: 15px;
    padding: 20px;
}
.day {
    background: #13243a;
    border: 1px solid #294763;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
}
h1,h2,h3 {
    color: #eaf6ff;
}
</style>
""", unsafe_allow_html=True)


def generate_trip(data):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("Gemini API key is missing.")

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/"
        f"models/{MODEL}:generateContent"
    )

    prompt = f"""
Create a professional travel itinerary.
Return ONLY valid JSON.

Trip details:
{json.dumps(data)}

Use this structure:
{{
 "title":"Trip title",
 "overview":"Trip overview",
 "days":[
  {{
   "day":1,
   "title":"Day title",
   "morning":"Activity",
   "afternoon":"Activity",
   "evening":"Activity",
   "cost":2000
  }}
 ],
 "budget":{{
  "transport":3000,
  "hotel":4000,
  "food":2000,
  "activities":1500,
  "local_transport":1000,
  "buffer":1000,
  "total":12500
 }},
 "hotels":["Stay recommendation"],
 "food":["Local food recommendation"],
 "tips":["Travel tip"]
}}

Create exactly {data['days']} days.
Use INR. Clearly label costs as estimates.
Do not invent live prices, bookings or availability.
Make budget calculations consistent.
"""

    response = requests.post(
        url,
        params={"key": key},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.6,
                "maxOutputTokens": 4500,
                "responseMimeType": "application/json"
            }
        },
        timeout=90
    )

    if response.status_code != 200:
        raise RuntimeError(response.text)

    result = response.json()
    text = result["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(text)


def make_pdf(trip):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    content = [
        Paragraph("VOYAGE AI - TRAVEL ITINERARY", styles["Title"]),
        Spacer(1, 20),
        Paragraph(trip["title"], styles["Heading1"]),
        Paragraph(trip["overview"], styles["BodyText"]),
        Spacer(1, 20)
    ]

    for day in trip["days"]:
        content.append(
            Paragraph(
                f"Day {day['day']} - {day['title']}",
                styles["Heading2"]
            )
        )
        for period in ["morning", "afternoon", "evening"]:
            content.append(
                Paragraph(
                    f"<b>{period.title()}:</b> {day[period]}",
                    styles["BodyText"]
                )
            )
        content.append(Spacer(1, 12))

    content.append(Paragraph("Budget Breakdown", styles["Heading1"]))
    for name, value in trip["budget"].items():
        content.append(
            Paragraph(f"{name.title()}: Rs. {value}", styles["BodyText"])
        )

    doc.build(content)
    return buffer.getvalue()


st.markdown("""
<div class="hero">
    <p>✦ YOUR PERSONAL AI TRAVEL STUDIO</p>
    <h1>Explore More. Travel Smarter.</h1>
    <p>Intelligent travel planning designed around your budget and interests.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("✈️ Voyage AI")
    st.caption("TRAVEL STUDIO")
    st.divider()

    st.subheader("Plan your journey")

    destination = st.text_input("Destination", "Goa")
    origin = st.text_input("Starting city", "Nagpur")
    days = st.number_input("Duration (days)", 1, 30, 3)
    travellers = st.number_input("Travellers", 1, 20, 2)
    budget = st.number_input("Total budget (₹)", 500, 1000000, 15000)
    interests = st.text_area(
        "Travel interests",
        "Beaches, food, sightseeing, adventure"
    )

    generate = st.button(
        "✦ CREATE MY TRIP",
        use_container_width=True
    )

if "trip" not in st.session_state:
    st.session_state.trip = None

if generate:
    if not destination.strip() or not origin.strip():
        st.error("Enter your destination and starting city.")
    else:
        details = {
            "destination": destination,
            "origin": origin,
            "days": int(days),
            "travellers": int(travellers),
            "budget_inr": int(budget),
            "interests": interests
        }

        with st.spinner("Voyage AI is designing your journey..."):
            try:
                st.session_state.trip = generate_trip(details)
                st.session_state.details = details
            except Exception as error:
                st.error(f"Unable to generate trip: {error}")

trip = st.session_state.trip

if trip:
    details = st.session_state.details

    st.title(trip["title"])
    st.write(trip["overview"])

    a, b, c, d = st.columns(4)

    with a:
        st.metric("DESTINATION", details["destination"])
    with b:
        st.metric("DURATION", f"{details['days']} days")
    with c:
        st.metric("TRAVELLERS", details["travellers"])
    with d:
        st.metric("BUDGET", f"₹{details['budget_inr']:,}")

    tab1, tab2, tab3 = st.tabs([
        "🗓 ITINERARY",
        "💰 BUDGET ANALYSIS",
        "📍 TRAVEL GUIDE"
    ])

    with tab1:
        st.subheader("Your day-by-day experience")

        for day in trip["days"]:
            st.markdown(f"""
            <div class="day">
                <h3>DAY {day['day']} · {day['title']}</h3>
                <p><b>☀️ Morning</b><br>{day['morning']}</p>
                <p><b>🌤 Afternoon</b><br>{day['afternoon']}</p>
                <p><b>🌙 Evening</b><br>{day['evening']}</p>
                <p>Estimated spend: ₹{day['cost']:,}</p>
            </div>
            """, unsafe_allow_html=True)

    with tab2:
        st.subheader("Your estimated budget")

        budget_data = trip["budget"]
        categories = {
            k.replace("_", " ").title(): v
            for k, v in budget_data.items()
            if k != "total" and isinstance(v, (int, float))
        }

        col1, col2 = st.columns([1.3, 1])

        with col1:
            fig = px.pie(
                names=list(categories.keys()),
                values=list(categories.values()),
                hole=0.65
            )
            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#08111f"
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            for name, value in categories.items():
                st.metric(name, f"₹{value:,.0f}")

        st.metric("TOTAL ESTIMATED COST", f"₹{budget_data['total']:,}")

    with tab3:
        left, right = st.columns(2)

        with left:
            st.subheader("🏨 Stay recommendations")
            for item in trip["hotels"]:
                st.write("•", item)

            st.subheader("🍜 Local food")
            for item in trip["food"]:
                st.write("•", item)

        with right:
            st.subheader("✦ Travel tips")
            for item in trip["tips"]:
                st.write("•", item)

    st.divider()

    pdf = make_pdf(trip)

    st.download_button(
        "⬇ DOWNLOAD YOUR PDF ITINERARY",
        data=pdf,
        file_name="Voyage_AI_Itinerary.pdf",
        mime="application/pdf"
    )

else:
    st.subheader("Your next adventure starts here.")

    a, b, c = st.columns(3)

    with a:
        st.markdown(
            '<div class="metric"><h3>01 · AI PLANNING</h3>'
            '<p>Personalized travel experiences.</p></div>',
            unsafe_allow_html=True
        )

    with b:
        st.markdown(
            '<div class="metric"><h3>02 · SMART BUDGET</h3>'
            '<p>Understand your estimated expenses.</p></div>',
            unsafe_allow_html=True
        )

    with c:
        st.markdown(
            '<div class="metric"><h3>03 · TRAVEL GUIDE</h3>'
            '<p>Explore your destination with confidence.</p></div>',
            unsafe_allow_html=True
        )

st.divider()
st.caption("VOYAGE AI · POWERED BY GOOGLE GEMINI · ESTIMATES ONLY")
