# NatKube – Batfish Network Demo 🚀

Una interfaz interactiva construida con **Streamlit** para interactuar con el motor de análisis de red **Batfish**.

## 📋 Características
- **Generación Dinámica:** Crea snapshots de red con configuraciones Cisco IOS de forma programática.
- **Auditoría de Rutas:** Inspecciona tablas de enrutamiento OSPF y BGP.
- **Análisis de Alcance:** Simula tráfico entre hosts para validar conectividad extremo a extremo.
- **Análisis Diferencial:** Compara un escenario de referencia contra uno candidato para predecir el impacto de un cambio.

## 🛠 Requisitos
- Python 3.10+
- Docker
- PyBatfish

## 🚀 Instalación y Uso

1. **Levantar Batfish:**
   ```bash
   docker run -d --name batfish -p 9997:9997 -p 9996:9996 batfish/allinone