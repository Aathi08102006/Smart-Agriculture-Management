from datetime import date
import pandas as pd
import streamlit as st
from backend import farm_service as service

def money(paise):
    return f"₹{paise/100:,.2f}"

def fmt_date(value):
    return date.fromisoformat(value)

def notice():
    if "notice" in st.session_state:
        st.success(st.session_state.pop("notice"))

def complete(message):
    st.session_state["notice"]=message
    st.rerun()

def attempt(action, message):
    try:
        action()
    except ValueError as exc:
        st.error(str(exc))
    else:
        complete(message)

def records_table(rows, columns, filename):
    if not rows:
        st.info("No records yet.")
        return
    df=pd.DataFrame([{label: (r[k]/100 if k.endswith("_paise") else r[k]) for k,label in columns.items()} for r in rows])
    formats={label:st.column_config.NumberColumn(label,format="₹%.2f")
             for key,label in columns.items() if key.endswith("_paise")}
    st.dataframe(df,hide_index=True,use_container_width=True,column_config=formats)
    # Prefix potentially executable spreadsheet strings in exported CSV only.
    safe=df.copy()
    for col in safe.select_dtypes(include=["object"]).columns:
        safe[col]=safe[col].map(lambda x: "'"+x if isinstance(x,str) and x.lstrip().startswith(("=","+","-","@")) else x)
    st.download_button("Download CSV",safe.to_csv(index=False).encode("utf-8"),file_name=filename,mime="text/csv",key=f"csv_{filename}")

def select_crop():
    crops=service.crops()
    if not crops:
        st.info("Add a crop in Crop management before creating this record.")
        return None
    mapping={r["id"]:f'{r["name"]} · {r["plot"]}' for r in crops}
    return st.selectbox("Crop",list(mapping),format_func=mapping.get)

def delete_form(rows,table,label_fn):
    if not rows:
        return
    with st.expander("Delete a record"):
        mapping={r["id"]:label_fn(r) for r in rows}
        with st.form(f"delete_{table}_{st.session_state.get('page','')}"):
            record_id=st.selectbox("Select record",list(mapping),format_func=mapping.get)
            confirmed=st.checkbox("Confirm permanent deletion")
            submitted=st.form_submit_button("Delete record")
        if submitted:
            if not confirmed:
                st.warning("Confirm deletion before proceeding.")
            else:
                attempt(lambda:service.delete_record(table,record_id),"Record deleted.")
