import streamlit as st
import plotly.graph_objects as go
from auditor import audit_password

st.set_page_config(
    page_title="PassGuard | Password Security",
    page_icon="🔐",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #f1f5f9;
}
.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}
.hero {
    padding: 28px;
    border: 1px solid #26334d;
    border-radius: 18px;
    background: linear-gradient(120deg, #151f38, #101729);
    margin-bottom: 25px;
}
.hero h1 {
    font-size: 42px;
    margin: 0;
    color: #ffffff;
}
.hero p {
    color: #a8b6cc;
    font-size: 16px;
}
.metric-card {
    background: #151f33;
    border: 1px solid #293750;
    padding: 20px;
    border-radius: 14px;
    min-height: 115px;
}
.metric-label {
    color: #9aabc4;
    font-size: 13px;
}
.metric-value {
    font-size: 27px;
    font-weight: 700;
    color: white;
    margin-top: 8px;
}
div.stButton > button {
    background: #3978f6;
    color: white;
    border: 0;
    border-radius: 10px;
    padding: 12px 25px;
    font-weight: 600;
}
div.stButton > button:hover {
    background: #245ed0;
    color: white;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>🔐 PassGuard</h1>
    <p>Professional password strength auditor · Private local analysis</p>
</div>
""", unsafe_allow_html=True)

left, right = st.columns([1.1, 0.9], gap="large")

with left:
    st.subheader("Password analysis")
    st.write("Enter a password to evaluate its strength.")

    with st.form("password_form"):
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter a password to test"
        )
        submitted = st.form_submit_button(
            "Analyze password",
            width="stretch"
        )

    st.caption("Your password is analyzed locally. It is not sent to an API or saved to disk.")

with right:
    st.subheader("Security checklist")
    st.markdown("""
    - Use at least 12–16 characters.
    - Avoid predictable sequences.
    - Avoid personal information.
    - Use a unique password for every account.
    - Store passwords in a reputable password manager.
    """)

if submitted:
    if not password:
        st.warning("Please enter a password first.")
    else:
        try:
            result = audit_password(password)

            st.divider()
            st.subheader("Analysis results")

            score = result["score"]
            rating = result["rating"]

            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">SECURITY SCORE</div>
                    <div class="metric-value">{score}/100</div>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">STRENGTH RATING</div>
                    <div class="metric-value">{rating}</div>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">PASSWORD LENGTH</div>
                    <div class="metric-value">{result["length"]} characters</div>
                </div>
                """, unsafe_allow_html=True)

            gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=score,
                title={"text": "Password strength score"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#3978f6"},
                    "steps": [
                        {"range": [0, 40], "color": "#4b2029"},
                        {"range": [40, 65], "color": "#59451f"},
                        {"range": [65, 85], "color": "#244b45"},
                        {"range": [85, 100], "color": "#1c5940"}
                    ]
                }
            ))
            gauge.update_layout(
                height=280,
                paper_bgcolor="#0b1020",
                font={"color": "white"},
                margin=dict(t=55, b=15, l=25, r=25)
            )

            st.plotly_chart(gauge, width="stretch")

            st.subheader("Estimated entropy")
            st.write(
                f'{result["estimated_entropy_bits"]} bits'
            )
            st.caption(
                "Entropy is an estimate based on character variety and length, "
                "not a guarantee of real-world security."
            )

            st.divider()
            issue_col, tip_col = st.columns(2)

            with issue_col:
                st.subheader("Detected issues")
                if result["issues"]:
                    for issue in result["issues"]:
                        st.warning(issue)
                else:
                    st.success("No issues detected by these checks.")

            with tip_col:
                st.subheader("Recommendations")
                for tip in result["recommendations"]:
                    st.info(tip)

            st.caption(
                "PassGuard uses local heuristics. It does not check leaked-password "
                "databases or guarantee that a password is secure."
            )

        except (ValueError, TypeError) as error:
            st.error(str(error))

st.divider()
st.caption("PASSGUARD · Local Password Security Auditor · Built for cybersecurity learning")