from datetime import date
import streamlit as st
from backend import farm_service as service
from frontend.styles import heading,kpi_grid
from frontend.common import attempt,select_crop,records_table,delete_form,money

def harvest_page():
    heading("Harvest & sales","Record harvested quantities and selling prices to calculate revenue.")
    rows=service.harvests()
    kpi_grid([("Harvest quantity",f'{sum(r["quantity"] for r in rows):,.2f} kg',"Total recorded sold quantity","✳","",False),
              ("Recorded revenue",money(sum(r["revenue_paise"] for r in rows)),"Total harvest sales","↗","blue",False)])
    records,add=st.tabs(["Harvest records","Record harvest"])
    with records:
        records_table(rows,{"id":"ID","crop_name":"Crop","plot":"Field","harvest_date":"Date","quantity":"Quantity (kg)","price_paise":"Price (₹/kg)","revenue_paise":"Revenue (₹)","notes":"Notes"},"harvests.csv")
        delete_form(rows,"harvests",lambda r:f'#{r["id"]} · {r["crop_name"]} · {r["harvest_date"]}')
    with add:
        with st.form("new_harvest"):
            crop=select_crop()
            day=st.date_input("Harvest / sale date",value=date.today())
            a,b=st.columns(2)
            quantity=a.number_input("Quantity sold (kg)",min_value=.01,max_value=1000000.,value=1.,step=1.)
            price=b.number_input("Selling price per kg (₹)",min_value=0.,max_value=1000000.,value=0.,step=1.,format="%.2f")
            notes=st.text_area("Notes (optional)",max_chars=1000)
            submitted=st.form_submit_button("Record harvest",type="primary",use_container_width=True,disabled=crop is None)
        if submitted and crop is not None: attempt(lambda:service.add_harvest(crop,day,quantity,price,notes),"Harvest recorded.")

def expenses_page():
    heading("Farm expenses","Track labour, seeds, electricity and other operating costs.")
    rows=service.expenses()
    stats=service.dashboard()
    kpi_grid([("Other expenses",money(sum(r["amount_paise"] for r in rows)),"Recorded non-task expenses","₹","gold",False),
              ("Total expenses",money(stats["cost_paise"]),"Including completed tasks","₹","",False)])
    records,add=st.tabs(["Expense records","Add expense"])
    with records:
        records_table(rows,{"id":"ID","expense_date":"Date","category":"Category","amount_paise":"Amount (₹)","notes":"Notes"},"expenses.csv")
        delete_form(rows,"expenses",lambda r:f'#{r["id"]} · {r["category"]} · {r["expense_date"]}')
    with add:
        with st.form("new_expense"):
            day=st.date_input("Expense date",value=date.today())
            category=st.selectbox("Category",service.EXPENSE_CATEGORIES)
            amount=st.number_input("Amount (₹)",min_value=.01,max_value=1000000.,value=100.,step=10.,format="%.2f")
            notes=st.text_area("Notes (optional)",max_chars=1000,placeholder="e.g. Growth-light electricity")
            submitted=st.form_submit_button("Add expense",type="primary",use_container_width=True)
        if submitted: attempt(lambda:service.add_expense(day,category,amount,notes),"Expense recorded.")
        st.caption("Do not enter irrigation or fertilizer task cost here again; completed tasks are already included.")
