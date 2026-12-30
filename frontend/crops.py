from datetime import date,timedelta
import streamlit as st
from backend import farm_service as service
from frontend.styles import heading,kpi_grid,crop_cards
from frontend.common import attempt,records_table,delete_form,fmt_date

def crop_form(row=None):
    today=date.today()
    name=st.text_input("Crop name",value=row["name"] if row else "",max_chars=120,placeholder="e.g. Dragon fruit")
    plot=st.text_input("Field / plot",value=row["plot"] if row else "",max_chars=120,placeholder="e.g. North field")
    a,b=st.columns(2)
    area=a.number_input("Area (acres)",min_value=.01,max_value=100000.,value=float(row["area"]) if row else 1.,step=.1)
    status=b.selectbox("Growth status",service.CROP_STATUSES,index=service.CROP_STATUSES.index(row["status"]) if row else 1)
    a,b=st.columns(2)
    planted=a.date_input("Planting date",value=fmt_date(row["planted"]) if row else today)
    expected=b.date_input("Expected harvest",value=fmt_date(row["expected_harvest"]) if row else today+timedelta(days=90))
    notes=st.text_area("Notes (optional)",value=row["notes"] if row else "",max_chars=1000)
    return name,plot,area,planted,expected,status,notes

def show():
    heading("Crop management","Plan your fields and track each crop from planting to harvest.")
    rows=service.crops()
    kpi_grid([("All crops",str(len(rows)),"Recorded crop entries","✳","",False),
              ("Growing",str(sum(r["status"]=="Growing" for r in rows)),"Currently growing","↑","",False),
              ("Ready",str(sum(r["status"]=="Ready" for r in rows)),"Ready for harvest","✓","gold",False)])
    tab1,tab2,tab3=st.tabs(["Crop records","Add crop","Edit crop"])
    with tab1:
        a,b=st.columns([2,1])
        query=a.text_input("Search crop or field")
        status=b.selectbox("Filter status",("All",*service.CROP_STATUSES))
        filtered=[r for r in rows if (status=="All" or r["status"]==status) and query.casefold() in (r["name"]+" "+r["plot"]).casefold()]
        if filtered:
            crop_cards(filtered[:6])
        st.caption(f"{len(filtered)} matching records")
        records_table(filtered,{"id":"ID","name":"Crop","plot":"Field","area":"Acres","status":"Status","planted":"Planted","expected_harvest":"Expected harvest","notes":"Notes"},"crops.csv")
        delete_form(rows,"crops",lambda r:f'{r["name"]} · {r["plot"]}')
    with tab2:
        with st.form("crop_new"):
            values=crop_form()
            submitted=st.form_submit_button("Add crop",type="primary",use_container_width=True)
        if submitted: attempt(lambda:service.add_crop(*values),"Crop added.")
    with tab3:
        if not rows:
            st.info("Add a crop first.")
        else:
            by_id={r["id"]:r for r in rows}
            chosen=st.selectbox("Choose crop to edit",list(by_id),format_func=lambda i:f'{by_id[i]["name"]} · {by_id[i]["plot"]}')
            with st.form(f"crop_edit_{chosen}"):
                values=crop_form(by_id[chosen])
                submitted=st.form_submit_button("Save crop",type="primary",use_container_width=True)
            if submitted: attempt(lambda:service.edit_crop(chosen,*values),"Crop updated.")
