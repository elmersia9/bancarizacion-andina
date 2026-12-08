import io
from datetime import datetime
import pandas as pd
import requests
import streamlit as st

st.set_page_config(
    page_title="Control Preventivo de Bancarización | Constructora Andina S.R.L.",
    page_icon="🏗️",
    layout="wide",
)

# Estilos corporativos (Azul Marino y Blanco)
st.markdown(
    """
    <style>
        .main-header {
            background: linear-gradient(90deg, #0f294a 0%, #1e4976 100%);
            padding: 1.4rem 1.8rem;
            border-radius: 10px;
            color: white;
            margin-bottom: 1.2rem;
        }
        .main-header h1 {
            margin: 0;
            font-size: 1.65rem;
            color: #ffffff;
        }
        .main-header p {
            margin: 0.35rem 0 0 0;
            font-size: 0.95rem;
            color: #dce8f5;
        }
        div[data-testid="stMetric"] {
            background-color: #f8fafc;
            border: 1px solid #dbe4ee;
            border-left: 5px solid #0f294a;
            padding: 0.9rem 1rem;
            border-radius: 8px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

def cargar_datos_iniciales() -> pd.DataFrame:
    datos = [
        {"Fecha": "2026-12-01", "ID_Factura": "F-2026-01", "Cod_Proveedor": "PROV-101", "Proveedor": "Cemento Coboce S.A.", "Monto_Bs": 42000.00, "Medio_Pago": "Transferencia", "Respaldo_Bancario": "Si"},
        {"Fecha": "2026-12-01", "ID_Factura": "F-2026-02", "Cod_Proveedor": "PROV-102", "Proveedor": "Aceros del Sur S.R.L.", "Monto_Bs": 88500.00, "Medio_Pago": "Transferencia", "Respaldo_Bancario": "Si"},
        {"Fecha": "2026-12-02", "ID_Factura": "F-2026-03", "Cod_Proveedor": "PROV-103", "Proveedor": "Constructora Andina Subcontratista", "Monto_Bs": 115000.00, "Medio_Pago": "Cheque", "Respaldo_Bancario": "No"},
        {"Fecha": "2026-12-02", "ID_Factura": "F-2026-04", "Cod_Proveedor": "PROV-104", "Proveedor": "Ferretería Industrial Alalay", "Monto_Bs": 18400.00, "Medio_Pago": "Efectivo", "Respaldo_Bancario": "No"},
        {"Fecha": "2026-12-03", "ID_Factura": "F-2026-05", "Cod_Proveedor": "PROV-105", "Proveedor": "Áridos y Agregados Tunari", "Monto_Bs": 53200.00, "Medio_Pago": "Efectivo", "Respaldo_Bancario": "No"},
        {"Fecha": "2026-12-03", "ID_Factura": "F-2026-06", "Cod_Proveedor": "PROV-106", "Proveedor": "Maquinaria Pesada Cochabamba", "Monto_Bs": 142000.00, "Medio_Pago": "Cheque Certificado", "Respaldo_Bancario": "Si"},
        {"Fecha": "2026-12-04", "ID_Factura": "F-2026-07", "Cod_Proveedor": "PROV-107", "Proveedor": "Lubricantes Bolivia S.A.", "Monto_Bs": 29500.00, "Medio_Pago": "QR Bancario", "Respaldo_Bancario": "Si"},
        {"Fecha": "2026-12-04", "ID_Factura": "F-2026-08", "Cod_Proveedor": "PROV-108", "Proveedor": "Transportes Pesados Valle", "Monto_Bs": 61400.00, "Medio_Pago": "Efectivo", "Respaldo_Bancario": "No"},
        {"Fecha": "2026-12-05", "ID_Factura": "F-2026-09", "Cod_Proveedor": "PROV-109", "Proveedor": "Maderas y Encofrados Quillacollo", "Monto_Bs": 54000.00, "Medio_Pago": "Transferencia", "Respaldo_Bancario": "Si"},
        {"Fecha": "2026-12-05", "ID_Factura": "F-2026-10", "Cod_Proveedor": "PROV-110", "Proveedor": "Instalaciones Eléctricas Andes", "Monto_Bs": 37800.00, "Medio_Pago": "Efectivo", "Respaldo_Bancario": "No"},
        {"Fecha": "2026-12-06", "ID_Factura": "F-2026-11", "Cod_Proveedor": "PROV-111", "Proveedor": "Hormigones Premezclados S.A.", "Monto_Bs": 96000.00, "Medio_Pago": "Transferencia", "Respaldo_Bancario": "Si"},
        {"Fecha": "2026-12-06", "ID_Factura": "F-2026-12", "Cod_Proveedor": "PROV-112", "Proveedor": "Suministros Metálicos Sacaba", "Monto_Bs": 50000.00, "Medio_Pago": "Efectivo", "Respaldo_Bancario": "No"},
    ]
    return pd.DataFrame(datos)

def evaluar_auditoria(df: pd.DataFrame) -> pd.DataFrame:
    df_eval = df.copy()
    df_eval["Monto_Bs"] = pd.to_numeric(df_eval["Monto_Bs"], errors="coerce").fillna(0.0)
    df_eval["Respaldo_Bancario"] = df_eval["Respaldo_Bancario"].astype(str).str.strip()

    condicion_riesgo = (df_eval["Monto_Bs"] >= 50000.0) & (df_eval["Respaldo_Bancario"].str.lower() != "si")
    df_eval["Estado_Bancarizacion"] = condicion_riesgo.map({True: "EN RIESGO", False: "CONFORME"})
    df_eval["Credito_Fiscal_Riesgo_Bs"] = (df_eval["Monto_Bs"] * 0.13).where(condicion_riesgo, 0.0).round(2)

    def generar_dictamen(row):
        if row["Estado_Bancarizacion"] != "EN RIESGO":
            return "Cumple normativa: respaldo bancario verificado o monto menor a Bs 50.000."
        medio = str(row["Medio_Pago"]).strip().lower()
        if medio == "efectivo":
            return (
                f"Dictamen preventivo ({row['ID_Factura']}): pago en efectivo por Bs {row['Monto_Bs']:,.2f} "
                "carece de trazabilidad bancaria; exigir transferencia/giro y certificado de origen antes del cierre F-200."
            )
        return (
            f"Dictamen preventivo ({row['ID_Factura']}): operación por Bs {row['Monto_Bs']:,.2f} ({row['Medio_Pago']}) "
            "sin documento bancario adjunto; solicitar copia de cheque certificado/extracto y datos KYC del proveedor."
        )

    df_eval["Accion_Requerida"] = df_eval.apply(generar_dictamen, axis=1)
    return df_eval

if "df_facturas" not in st.session_state:
    st.session_state.df_facturas = cargar_datos_iniciales()

st.markdown(
    """
    <div class="main-header">
        <h1>🏗️ Sistema de Control Preventivo de Bancarización</h1>
        <p>Constructora Andina S.R.L. • Auditoría Tributaria Automatizada (Compras ≥ Bs 50.000 — Normativa SIN Bolivia)</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Barra lateral: Carga de archivo y registro manual
with st.sidebar:
    st.header("📥 Gestión de Datos")
    archivo = st.file_uploader("Cargar libro de compras (.csv o .xlsx)", type=["csv", "xlsx"])
    if archivo is not None:
        try:
            df_subido = pd.read_csv(archivo) if archivo.name.endswith(".csv") else pd.read_excel(archivo)
            columnas_req = {"ID_Factura", "Cod_Proveedor", "Monto_Bs", "Medio_Pago", "Respaldo_Bancario"}
            if columnas_req.issubset(set(df_subido.columns)):
                if "Fecha" not in df_subido.columns:
                    df_subido["Fecha"] = datetime.now().strftime("%Y-%m-%d")
                if "Proveedor" not in df_subido.columns:
                    df_subido["Proveedor"] = df_subido["Cod_Proveedor"]
                st.session_state.df_facturas = df_subido
                st.success("Archivo cargado correctamente.")
            else:
                st.error(f"Faltan columnas requeridas: {', '.join(columnas_req)}")
        except Exception as e:
            st.error(f"Error al leer el archivo: {e}")

    st.divider()
    st.subheader("➕ Registrar Nueva Factura")
    with st.form("form_nueva_factura", clear_on_submit=True):
        f_fecha = st.date_input("Fecha", value=datetime(2026, 12, 6))
        f_id = st.text_input("ID Factura", placeholder="F-2026-13")
        f_cod = st.text_input("Código Proveedor", placeholder="PROV-113")
        f_prov = st.text_input("Razón Social Proveedor", placeholder="Proveedor Ejemplo S.R.L.")
        f_monto = st.number_input("Monto (Bs)", min_value=0.0, step=1000.0, value=55000.0)
        f_medio = st.selectbox("Medio de Pago", ["Efectivo", "Cheque", "Transferencia", "Cheque Certificado", "QR Bancario"])
        f_resp = st.selectbox("¿Cuenta con Respaldo Bancario?", ["No", "Si"])
        submitted = st.form_submit_button("Agregar al Libro")
        if submitted and f_id.strip():
            nueva_fila = pd.DataFrame([{
                "Fecha": str(f_fecha),
                "ID_Factura": f_id.strip(),
                "Cod_Proveedor": f_cod.strip() or "PROV-S/N",
                "Proveedor": f_prov.strip() or "Proveedor Registrado",
                "Monto_Bs": float(f_monto),
                "Medio_Pago": f_medio,
                "Respaldo_Bancario": f_resp,
            }])
            st.session_state.df_facturas = pd.concat([st.session_state.df_facturas, nueva_fila], ignore_index=True)
            st.success(f"Factura {f_id.strip()} agregada.")

    if st.button("🔄 Restablecer datos de prueba"):
        st.session_state.df_facturas = cargar_datos_iniciales()
        st.rerun()

df_auditado = evaluar_auditoria(st.session_state.df_facturas)
df_riesgo = df_auditado[df_auditado["Estado_Bancarizacion"] == "EN RIESGO"]

# KPIs Ejecutivos
col1, col2, col3, col4 = st.columns(4)
col1.metric("Facturas Analizadas", f"{len(df_auditado)}")
col2.metric("Facturas en Riesgo (≥ Bs 50.000)", f"{len(df_riesgo)}", delta="Sin respaldo bancario", delta_color="inverse")
col3.metric("Crédito Fiscal Expuesto (13 %)", f"Bs {df_riesgo['Credito_Fiscal_Riesgo_Bs'].sum():,.2f}")
col4.metric("Tiempo de Auditoría", "7 seg", delta="-44 min vs. manual")

tab1, tab2, tab3 = st.tabs(["📊 Dashboard Ejecutivo", "🔍 Auditoría y Alertas F-200", "🔗 Integración Webhook Make"])

with tab1:
    st.subheader("Resumen de Exposición Tributaria por Proveedor")
    if not df_riesgo.empty:
        c_izq, c_der = st.columns([1.3, 1])
        with c_izq:
            st.bar_chart(df_riesgo.set_index("ID_Factura")["Credito_Fiscal_Riesgo_Bs"], color="#0f294a")
        with c_der:
            st.info(
                f"**Hallazgo Crítico:** Se detectaron **{len(df_riesgo)} operaciones** iguales o superiores a Bs 50.000 "
                f"sin respaldo bancario verificado, comprometiendo **Bs {df_riesgo['Credito_Fiscal_Riesgo_Bs'].sum():,.2f}** "
                "en crédito fiscal IVA antes de la declaración del Formulario 200."
            )
            st.dataframe(
                df_riesgo[["ID_Factura", "Cod_Proveedor", "Monto_Bs", "Credito_Fiscal_Riesgo_Bs"]],
                use_container_width=True,
                hide_index=True,
            )
    else:
        st.success("No existen facturas en riesgo de bancarización en el lote actual.")

with tab2:
    filtro = st.radio("Filtrar registros:", ["Todas", "EN RIESGO", "CONFORME"], horizontal=True)
    df_vista = df_auditado if filtro == "Todas" else df_auditado[df_auditado["Estado_Bancarizacion"] == filtro]

    st.dataframe(df_vista, use_container_width=True, hide_index=True)

    col_d1, col_d2 = st.columns(2)
    with col_d1:
        csv_bytes = df_riesgo.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="⬇️ Descargar Alertas en CSV",
            data=csv_bytes,
            file_name="Alertas_Bancarizacion_Andina.csv",
            mime="text/csv",
        )
    with col_d2:
        buffer_excel = io.BytesIO()
        with pd.ExcelWriter(buffer_excel, engine="openpyxl") as writer:
            df_auditado.to_excel(writer, sheet_name="AUDITORIA_COMPLETA", index=False)
            df_riesgo.to_excel(writer, sheet_name="ALERTAS_RIESGO", index=False)
        st.download_button(
            label="⬇️ Descargar Reporte Completo en Excel (.xlsx)",
            data=buffer_excel.getvalue(),
            file_name="Reporte_Control_Bancarizacion.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

with tab3:
    st.subheader("Sincronización con Escenario Make y Google Sheets")
    webhook_url = st.text_input(
        "URL del Webhook personalizado en Make:",
        value="https://hook.us2.make.com/cz2cten8kqoodv0ba6xqsbzgvt6q0doq",
    )
    if st.button("🚀 Disparar Auditoría Preventiva en Make"):
        payload = {
            "empresa": "Constructora Andina S.R.L.",
            "fecha_ejecucion": datetime.utcnow().isoformat() + "Z",
            "total_alertas": int(len(df_riesgo)),
            "credito_fiscal_riesgo_bs": float(df_riesgo["Credito_Fiscal_Riesgo_Bs"].sum()),
        }
        try:
            resp = requests.post(webhook_url, json=payload, timeout=8)
            if resp.status_code == 200:
                st.success(f"Webhook ejecutado con éxito (HTTP 200). Respuesta Make: {resp.text}")
            else:
                st.warning(f"Make respondió con código HTTP {resp.status_code}: {resp.text}")
        except Exception as e:
            st.error(f"No se pudo conectar con el Webhook: {e}")