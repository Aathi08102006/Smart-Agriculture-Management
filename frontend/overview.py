
from datetime import date
import altair as alt
import pandas as pd
import streamlit as st
from backend import farm_service as service
from frontend.styles import banner,kpi_grid,task,crop_cards
from frontend.common import money,complete

def show():
    today=date.today()
    banner(today.strftime("%A, %d %B %Y"))
    stats=service.dashboard()
    crops=service.crops()
    pending=[r for r in service.activities() if r["status"]=="Pending"]
    actions=st.columns(3)
    actions[0].button("Manage crops",type="primary",on_click=lambda:st.session_state.update(page="Crop management"),use_container_width=True)
    actions[1].button("Schedule irrigation",on_click=lambda:st.session_state.update(page="Irrigation"),use_container_width=True)
    actions[2].button("Record harvest",on_click=lambda:st.session_state.update(page="Harvest & sales"),use_container_width=True)
    kpi_grid([
        ("Active crops",str(stats["active"]),f'{stats["area"]:g} acres under cultivation',"✳","",False),
        ("Harvest revenue",money(stats["revenue_paise"]),"Recorded sales","↗","blue",False),
        ("Operating expenses",money(stats["cost_paise"]),"Including completed task costs","₹","gold",False),
        ("Net recorded profit",money(stats["profit_paise"]),"Revenue minus recorded expenses","=","",stats["profit_paise"]<0)])
    if service.sample_available() and not crops and not pending and not service.activities() and not service.harvests() and not service.expenses():
        with st.container(border=True):
            a,b=st.columns([3,1.3])
            a.markdown("**Try an example farm** — load fictional records to explore the dashboard.")
            if b.button("Load sample farm",use_container_width=True):
                if service.load_sample(): complete("Sample farm loaded.")
                else: st.info("Sample data is available only in an empty database.")
    left,right=st.columns([1.65,1],gap="large")
    with left:
        with st.container(border=True):
            st.subheader("Financial performance - V3")
            st.caption("Monthly recorded revenue and expenses · INR")
            if stats["monthly"]:
                df=pd.DataFrame(stats["monthly"])
                df["Revenue"]=df["revenue_paise"]/100
                df["Expenses"]=df["cost_paise"]/100
                chart=df.melt(id_vars=["month"],value_vars=["Revenue","Expenses"],var_name="Type",value_name="Amount")
                viz=alt.Chart(chart).mark_bar(cornerRadiusTopLeft=5,cornerRadiusTopRight=5).encode(
                    x=alt.X("month:N",title=None,axis=alt.Axis(labelAngle=0,labelColor="#961e1e",labelPadding=10)),
                    xOffset="Type:N",
                    y=alt.Y("Amount:Q",title=None,axis=alt.Axis(format="~s",labelColor="#a52424")),
                    color=alt.Color("Type:N",scale=alt.Scale(domain=["Revenue","Expenses"],range=["#9b2020","#5f300e"]),legend=alt.Legend(orient="top",title=None)),
                    tooltip=[alt.Tooltip("month:N",title="Month"),"Type:N",alt.Tooltip("Amount:Q",format=",.2f",title="INR")]
                ).properties(height=290).configure_view(stroke=None).configure_axis(gridColor="#eadfdf",domain=False,tickSize=0)
                st.altair_chart(viz,use_container_width=True)
            else:
                st.info("Record harvest sales or expenses to see performance over time.")
            st.button("View harvest & sales",on_click=lambda:st.session_state.update(page="Harvest & sales"))
    with right:
        with st.container(border=True):
            st.subheader("Upcoming activities")
            overdue=sum(r["due_date"]<today.isoformat() for r in pending)
            st.caption(f'{len(pending)} pending · {overdue} overdue')
            for row in pending[:5]:
                task(row,today.isoformat())
            if not pending:
                st.info("No pending activities.")
            st.button("Manage fertilizer",on_click=lambda:st.session_state.update(page="Fertilizer"),use_container_width=True)
    st.subheader("Crop portfolio")
    st.caption(f"{len(crops)} recorded crops · current growth status")
    if crops:
        crop_cards(crops[:6])
        if len(crops)>6: st.caption("Showing six most recently added crops.")
    else:
        st.info("Your crops will appear here once recorded.")
    st.button("View all crop records",on_click=lambda:st.session_state.update(page="Crop management"))
