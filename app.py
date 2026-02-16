import streamlit as st
import pandas as pd
from pybatfish.client.session import Session
from pybatfish.datamodel.flow import HeaderConstraints
import os
import subprocess
import sys

# -----------------------------
# Configuración inicial
# -----------------------------
# Nombre de la red en Batfish y host del contenedor Docker
NETWORK_NAME = "NatKubeDemo"
BF_HOST = "localhost"

# Inicialización de la sesión de Batfish
try:
    bf = Session(host=BF_HOST)
except Exception as e:
    st.error(f"No se pudo conectar con el servidor Batfish: {e}")

st.set_page_config(page_title="NatKube Batfish Demo", layout="wide", page_icon="🐍")

st.title("🐍 NatKube – Demo Batfish con Streamlit")
st.markdown("""
Simulación, validación y comparación de snapshots de red.
*Backend:* **Batfish (Docker)** | *Frontend:* **Streamlit**
---
""")

# -----------------------------
# Sidebar - Menú de Acciones
# -----------------------------
st.sidebar.header("Acciones de Red")

accion = st.sidebar.selectbox(
    "Selecciona una acción",
    [
        "1. Generar snapshot base",
        "2. Generar escenarios (Ref/Candidate)",
        "3. Cargar snapshot en Batfish",
        "4. Consultas básicas e Inspección",
        "5. Comparar snapshots"
    ]
)

# -----------------------------
# Lógica Principal
# -----------------------------

# 1. Generar snapshot base
if accion == "1. Generar snapshot base":
    st.subheader("🛠 Generar configuración base")
    if st.button("Ejecutar generación"):
        with st.spinner("Creando archivos de configuración..."):
            # sys.executable asegura que use el Python de tu entorno virtual (env)
            res = subprocess.run([sys.executable, "batfish/generar_snapshot_base.py"], capture_output=True, text=True)
            if res.returncode == 0:
                st.success("✅ Snapshot base generado en la carpeta `snapshot_natkube`.")
            else:
                st.error(f"Error: {res.stderr}")

# 2. Generar ref/candidate
elif accion == "2. Generar escenarios (Ref/Candidate)":
    st.subheader("🔄 Generar escenarios para comparación")
    if st.button("Generar Ref y Candidate"):
        res = subprocess.run([sys.executable, "batfish/generar_ref_y_candidate_bgp.py"], capture_output=True, text=True)
        if res.returncode == 0:
            st.success("✅ Escenarios 'snapshot_ref' y 'snapshot_candidate' creados.")
        else:
            st.error(f"Error: {res.stderr}")

# 3. Cargar snapshot
elif accion == "3. Cargar snapshot en Batfish":
    st.subheader("📥 Cargar snapshot al motor")
    
    # Listamos carpetas que contengan la palabra 'snapshot'
    opciones = [d for d in os.listdir('.') if os.path.isdir(d) and 'snapshot' in d]
    
    if not opciones:
        st.warning("No hay snapshots disponibles. Genera uno primero.")
    else:
        seleccion = st.selectbox("Selecciona carpeta física", opciones)
        nombre_bf = st.text_input("Nombre lógico", value="demo_actual")

        if st.button("Cargar en Batfish"):
            try:
                bf.set_network(NETWORK_NAME)
                bf.init_snapshot(seleccion, name=nombre_bf, overwrite=True)
                st.session_state['current_snap'] = nombre_bf
                st.success(f"✅ Snapshot '{nombre_bf}' cargado correctamente.")
            except Exception as e:
                st.error(f"Error al cargar en Batfish: {e}")

# 4. Consultas básicas
elif accion == "4. Consultas básicas e Inspección":
    st.subheader("🔍 Inspección de Estado de Red")
    
    snap = st.session_state.get('current_snap')
    if not snap:
        st.info("Por favor, carga un snapshot en la sección anterior primero.")
    else:
        st.write(f"Snapshot activo: **{snap}**")
        if st.button("Ejecutar Auditoría"):
            bf.set_network(NETWORK_NAME)
            bf.set_snapshot(snap)

            col1, col2 = st.columns(2)
            with col1:
                st.write("### Nodos detectados")
                df_nodes = bf.q.nodeProperties().answer().frame()
                st.dataframe(df_nodes[['Node', 'Configuration_Format']].astype(str))

            with col2:
                st.write("### Rutas en Core1")
                try:
                    df_routes = bf.q.routes(nodes="core1").answer().frame()
                    st.dataframe(df_routes[['Node', 'Network', 'Next_Hop_IP', 'Protocol']].astype(str))
                except:
                    st.warning("No se encontró el nodo 'core1'.")

            st.markdown("---")
            st.write("### Reachability clientA → clientB")
            # Solución al error de PyArrow: .astype(str)
            res_reach = bf.q.reachability(
                headers=HeaderConstraints(srcIps="10.0.0.100", dstIps="10.0.1.100")
            ).answer().frame()
            
            if res_reach.empty:
                st.error("No hay conectividad detectada.")
            else:
                st.dataframe(res_reach.astype(str))

# 5. Comparar snapshots
elif accion == "5. Comparar snapshots":
    st.subheader("⚖️ Comparar Reference vs Candidate")
    st.info("Esta acción compara el ruteo entre 'snapshot_ref' y 'snapshot_candidate'.")
    
    if st.button("Analizar Diferencias"):
        try:
            bf.set_network(NETWORK_NAME)
            
            # 1. Cargamos el snapshot de referencia
            bf.init_snapshot("snapshot_ref", name="ref", overwrite=True)
            # 2. Cargamos el snapshot candidato
            bf.init_snapshot("snapshot_candidate", name="cand", overwrite=True)

            st.write("#### 🛣️ Comparativa de Rutas")
            # La forma correcta de comparar rutas es usando la pregunta 'routes' 
            # especificando el snapshot de referencia
            diff_r = bf.q.routes().answer(snapshot="cand", reference_snapshot="ref").frame()
            
            if diff_r.empty:
                st.success("No se detectaron diferencias en las tablas de rutas.")
            else:
                st.dataframe(diff_r.astype(str))

            st.write("#### 📂 Comparativa de Configuración (Nodos)")
            diff_n = bf.q.nodeProperties().answer(snapshot="cand", reference_snapshot="ref").frame()
            st.dataframe(diff_n.astype(str))

        except Exception as e:
            st.error(f"Error técnico: {e}")
            st.warning("Asegúrate de que los archivos en 'batfish/' generen las carpetas 'snapshot_ref' y 'snapshot_candidate' correctamente.")