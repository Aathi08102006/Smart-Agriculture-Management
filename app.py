import streamlit as st
from database.connection import initialize_database
from backend import farm_service as service
from frontend.styles import apply_styles,brand
from frontend.common import notice,complete
from frontend import overview,crops,activities,finance

st.set_page_config(page_title="AgriSmart | Farm management",page_icon="🌱",layout="wide",initial_sidebar_state="expanded")
initialize_database()
apply_styles()
pages=("Overview","Crop management","Irrigation","Fertilizer","Harvest & sales","Expenses")
with st.sidebar:
    brand()
    page=st.radio("Farm workspace",pages,key="page")
    st.divider()
    if service.is_sample():
        st.warning("Sample farm data")
        with st.expander("Reset sample farm"):
            confirmed=st.checkbox("Delete all records in this sample database, including changes")
            if st.button("Clear sample farm",disabled=not confirmed):
                if service.clear_sample():
                    complete("Sample data cleared.")
    else:
        st.caption("Local farm workspace")
    st.caption("SQLite storage · INR · Acres")
notice()
if page=="Overview": overview.show()
elif page=="Crop management": crops.show()
elif page in ("Irrigation","Fertilizer"): activities.show(page)
elif page=="Harvest & sales": finance.harvest_page()
else: finance.expenses_page()
