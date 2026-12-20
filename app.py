
import streamlit as st

st.set_page_config(
    page_title="BioMed Equipment Copilot",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 BioMed Equipment Copilot")

st.subheader(
    "AI-Powered Biomedical Equipment Maintenance Assistant"
)

st.markdown("""
Welcome to BioMed Equipment Copilot.

An intelligent assistant designed for trained
hospital biomedical engineering personnel.
""")

st.divider()

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Manual Search",
        "Maintenance Tickets",
        "Spare Parts",
        "Preventive Maintenance"
    ]
)

if page == "Dashboard":
    st.header("Dashboard")
    st.success("Welcome to your BioMed Equipment Copilot!")

elif page == "Manual Search":
    st.header("Equipment Manual Search")
    question = st.text_input("Ask an equipment maintenance question")

    if st.button("Search"):
        if question:
            st.info(f"Your question: {question}")

elif page == "Maintenance Tickets":
    st.header("Maintenance Ticket")
    equipment = st.text_input("Equipment name")
    issue = st.text_area("Describe the problem")

    if st.button("Submit Ticket"):
        if equipment and issue:
            st.success("Maintenance ticket prepared successfully!")

elif page == "Spare Parts":
    st.header("Spare Parts Reference")

elif page == "Preventive Maintenance":
    st.header("Preventive Maintenance Planner")
