from datetime import date
import streamlit as st
from backend import farm_service as service
from frontend.styles import heading,kpi_grid
from frontend.common import attempt,select_crop,records_table,delete_form

def show(kind):
    unit="litres" if kind=="Irrigation" else "kg"
    heading(f"{kind} management",f"Schedule {kind.lower()} activities, record quantities and mark completed work.")
    rows=service.activities(kind)
    kpi_grid([("Pending",str(sum(r["status"]=="Pending" for r in rows)),"Scheduled tasks","◷","gold",False),
              ("Completed",str(sum(r["status"]=="Completed" for r in rows)),"Recorded completed tasks","✓","",False),
              ("Quantity completed",f'{sum(r["quantity"] for r in rows if r["status"]=="Completed"):g} {unit}',"Total completed quantity","≈","blue",False)])
    records,add=st.tabs(["Activity records","Schedule activity"])
    with records:
        status=st.selectbox("Filter status",("All",*service.ACTIVITY_STATUSES),key=f"{kind}_filter")
        filtered=[r for r in rows if status=="All" or r["status"]==status]
        records_table(filtered,{"id":"ID","crop_name":"Crop","plot":"Field","due_date":"Date","quantity":f"Quantity ({unit})","cost_paise":"Cost (₹)","status":"Status","notes":"Notes"},f"{kind.lower()}.csv")
        if rows:
            by_id={r["id"]:r for r in rows}
            chosen=st.selectbox("Update activity",list(by_id),format_func=lambda i:f'{by_id[i]["crop_name"]} · {by_id[i]["due_date"]} · #{i}')
            with st.form(f"{kind}_status_{chosen}"):
                new=st.selectbox("New status",service.ACTIVITY_STATUSES,index=service.ACTIVITY_STATUSES.index(by_id[chosen]["status"]))
                submitted=st.form_submit_button("Save status",type="primary")
            if submitted: attempt(lambda:service.set_activity_status(chosen,new),"Activity updated.")
        delete_form(rows,"activities",lambda r:f'#{r["id"]} · {r["crop_name"]} · {r["due_date"]}')
    with add:
        with st.form(f"new_{kind}"):
            crop=select_crop()
            due=st.date_input("Scheduled date",value=date.today())
            quantity=st.number_input(f"Quantity ({unit})",min_value=.01,max_value=1000000.,value=10.,step=1.)
            cost=st.number_input("Estimated / actual cost (₹)",min_value=0.,max_value=1000000.,step=50.,format="%.2f")
            notes=st.text_area("Notes (optional)",max_chars=1000)
            submitted=st.form_submit_button("Schedule activity",type="primary",use_container_width=True,disabled=crop is None)
        if submitted and crop is not None: attempt(lambda:service.add_activity(crop,kind,due,quantity,cost,notes),"Activity scheduled.")
        st.caption("Task cost is included in farm expenses only after the task is marked Completed.")
