import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# Configuración de la App
st.set_page_config(page_title="WMS COMPLETO", layout="centered")

# Función para crear la base de datos automáticamente
def iniciar_db():
    conn = sqlite3.connect('inventario_wms.db', check_same_thread=False)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS maestra (cod_int TEXT PRIMARY KEY, nombre TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS inventario (cod_int TEXT, cantidad REAL, ubicacion TEXT, fecha TEXT)")
    conn.commit()
    return conn

conn = iniciar_db()

st.title("📦 Mi Logística Móvil")
menu = st.tabs(["📥 ENTRADAS", "📤 SALIDAS"])

with menu[0]:
    st.subheader("Registrar Ingreso")
    with st.form("form_in"):
        f_cod = st.text_input("Código")
        f_nom = st.text_input("Nombre")
        f_can = st.number_input("Cantidad", min_value=0.0)
        f_ubi = st.text_input("Ubicación")
        if st.form_submit_button("GUARDAR"):
            cursor = conn.cursor()
            cursor.execute("INSERT OR IGNORE INTO maestra VALUES (?,?)", (f_cod, f_nom))
            cursor.execute("INSERT INTO inventario VALUES (?,?,?,?)", (f_cod, f_can, f_ubi, datetime.now().strftime('%Y-%m-%d')))
            conn.commit()
            st.success("Guardado con éxito")

with menu[1]:
    st.subheader("Registrar Salida")
    busqueda = st.text_input("Buscar producto...")
    if busqueda:
        df = pd.read_sql(f"SELECT rowid, * FROM inventario WHERE cod_int LIKE '%{busqueda}%' AND cantidad > 0", conn)
        if not df.empty:
            for i, r in df.iterrows():
                st.write(f"📍 {r['ubicacion']} | Stock: {r['cantidad']}")
                if st.button(f"Sacar 1 de {r['ubicacion']}", key=str(r['rowid'])):
                    conn.execute(f"UPDATE inventario SET cantidad = cantidad - 1 WHERE rowid = {r['rowid']}")
                    conn.commit()
                    st.rerun()
