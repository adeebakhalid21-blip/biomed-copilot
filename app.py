import streamlit as st
import manual_search
from groq import Groq
from datetime import datetime
from supabase import create_client, Client
@st.cache_resource
def get_supabase_client():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

supabase = get_supabase_client()

st.set_page_config(
    page_title="BioMed Equipment Copilot",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 BioMed Equipment Copilot")
st.caption("AI-powered Biomedical Engineering Assistant")

# Connect to Groq
try:
    client = Groq(
        api_key=st.secrets["GROQ_API_KEY"]
    )
    MODEL = st.secrets["GROQ_MODEL"]

except Exception:
    st.error("Groq configuration missing. Check Streamlit Secrets.")
    st.stop()

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Module",
    ["Dashboard", "AI Assistant", "Manual Search",
     "Maintenance Tickets", "Spare Parts",
     "Preventive Maintenance"]
)

if page == "Dashboard":
    st.header("Dashboard")
    st.success("BioMed Equipment Copilot is running!")
    st.write("Your AI-powered biomedical assistant.")

elif page == "AI Assistant":
    st.header("Biomedical AI Assistant")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask a biomedical engineering question...")

    if prompt:
        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )

        with st.chat_message("user"):
            st.markdown(prompt)

        try:
            with st.chat_message("assistant"):
                with st.spinner("Generating response..."):
                    response = client.chat.completions.create(
                        model=MODEL,
                        messages=[
                            {
                                "role": "system",
                                "content": "You are a careful biomedical engineering assistant."
                            },
                            *st.session_state.messages
                        ],
                        temperature=0.3,
                        max_completion_tokens=1500
                    )

                    answer = response.choices[0].message.content
                    st.markdown(answer)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

        except Exception as e:
            st.error(f"Groq API error: {e}")

elif page == "Manual Search":
    manual_search.show()



elif page == "Maintenance Tickets":
    st.header("Maintenance Tickets")

    st.subheader("Create Maintenance Ticket")

    with st.form("maintenance_ticket_form"):
        equipment = st.text_input("Equipment Name")
        issue = st.text_area("Fault / Issue Description")

        priority = st.selectbox(
            "Priority",
            ["Low", "Medium", "High", "Critical"]
        )

        reported_by = st.text_input("Reported By")

        submitted = st.form_submit_button("Create Ticket")

        if submitted:
            if equipment and issue:
                ticket_id = "BIO-" + datetime.now().strftime("%Y%m%d%H%M%S")

                ticket = {
                    "ticket_id": ticket_id,
                    "equipment": equipment,
                    "issue": issue,
                    "priority": priority,
                    "reported_by": reported_by
                }

                try:
                    supabase.table("maintenance_tickets").insert(ticket).execute()
                    st.success(f"Ticket {ticket_id} saved successfully!")
                except Exception as e:
                    st.error(f"Could not save ticket: {e}")
            else:
                st.warning("Please enter Equipment Name and Fault Description.")

    st.divider()

    st.subheader("Maintenance Ticket History")

    try:
        response = (
            supabase.table("maintenance_tickets")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        if response.data:
            for ticket in response.data:
                with st.expander(
                    f"{ticket['ticket_id']} | {ticket['equipment']} | {ticket['priority']}"
                ):
                    st.write("**Issue:**", ticket["issue"])
                    st.write("**Reported By:**", ticket["reported_by"])
                    st.write("**Created:**", ticket["created_at"])
        else:
            st.info("No maintenance tickets found.")

    except Exception as e:
        st.error(f"Could not load ticket history: {e}")




elif page == "Spare Parts":
    st.header("Spare Parts Reference")

    if "spare_parts" not in st.session_state:
        st.session_state.spare_parts = []

    st.subheader("Add Spare Part")

    with st.form("spare_parts_form"):
        part_name = st.text_input("Spare Part Name")
        part_number = st.text_input("Part Number")
        equipment = st.text_input("Compatible Equipment")
        manufacturer = st.text_input("Manufacturer")

        submitted = st.form_submit_button("Save Spare Part")

        if submitted:
            if part_name and part_number:
                st.session_state.spare_parts.append({
                    "Part Name": part_name,
                    "Part Number": part_number,
                    "Equipment": equipment,
                    "Manufacturer": manufacturer
                })

                st.success("Spare part saved successfully!")
            else:
                st.warning("Please enter Part Name and Part Number.")

    st.divider()

    st.subheader("Spare Parts Inventory")

    search = st.text_input("Search Spare Parts")

    filtered_parts = [
        part for part in st.session_state.spare_parts
        if search.lower() in str(part).lower()
    ]

    if filtered_parts:
        for part in filtered_parts:
            with st.expander(
                f"{part['Part Name']} | {part['Part Number']}"
            ):
                for key, value in part.items():
                    st.write(f"**{key}:** {value}")
    else:
        st.info("No matching spare parts found.")


elif page == "Preventive Maintenance":
    st.header("Preventive Maintenance Planner")

    if "pm_records" not in st.session_state:
        st.session_state.pm_records = []

    st.subheader("Schedule Preventive Maintenance")

    with st.form("pm_form"):
        equipment = st.text_input("Equipment Name")

        frequency = st.selectbox(
            "Maintenance Frequency",
            ["Weekly", "Monthly", "Quarterly", "Six Monthly", "Yearly"]
        )

        next_date = st.date_input("Next Maintenance Date")

        assigned_to = st.text_input("Assigned Technician")

        submitted = st.form_submit_button("Save Schedule")

        if submitted:
            if equipment:
                st.session_state.pm_records.append({
                    "Equipment": equipment,
                    "Frequency": frequency,
                    "Next Maintenance": next_date.strftime("%d-%m-%Y"),
                    "Assigned Technician": assigned_to
                })

                st.success("Maintenance schedule saved!")
            else:
                st.warning("Please enter Equipment Name.")

    st.divider()

    st.subheader("Maintenance Schedule")

    if st.session_state.pm_records:
        for record in st.session_state.pm_records:
            with st.expander(
                f"{record['Equipment']} | {record['Next Maintenance']}"
            ):
                for key, value in record.items():
                    st.write(f"**{key}:** {value}")
    else:
        st.info("No maintenance schedules created yet.")

