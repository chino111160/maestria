# ============================================================================
# GESTIÓN DE MEDICIONES - registrar, editar y sustituir los datos del CMI
# ============================================================================

import pandas as pd
import streamlit as st

import comun as C
import datos_cmi as D

C.aplicar_estilo()

st.markdown("## Gestión de mediciones")
st.caption("Las series cargadas por defecto son de **demostración**. Sustitúyelas aquí "
           "por las mediciones reales de la organización: todo lo demás se recalcula solo.")

conn = C.conectar()
objetivos = C.cargar_objetivos()
etiquetas = {f"{r['id']} · {r['kpi']}": r["id"] for _, r in objetivos.iterrows()}

tab1, tab2, tab3 = st.tabs(["Registrar medición", "Editar serie", "Importar / reiniciar"])

# ---------------------------------------------------------------------------
with tab1:
    with st.form("nueva_medicion"):
        col1, col2 = st.columns(2)
        etiqueta = col1.selectbox("Objetivo", list(etiquetas.keys()))
        obj_id = etiquetas[etiqueta]
        par = C.parametros(obj_id)
        periodo = col2.text_input("Periodo (AAAA-MM)", value=D.etiquetas_meses()[-1])
        col3, col4 = st.columns(2)
        valor = col3.number_input(f"Valor medido ({par['unidad']})",
                                  value=float(par["linea_base"]), step=0.1, format="%.2f")
        observacion = col4.text_input("Observación", value="")
        if st.form_submit_button("Guardar medición", type="primary"):
            try:
                anio, mes = periodo.split("-")
                indice = (int(anio) - D.INICIO_PLAN.year) * 12 + int(mes) - D.INICIO_PLAN.month + 1
                if indice < 1:
                    raise ValueError("el periodo es anterior al inicio del plan (2024-01)")
                conn.execute(
                    "INSERT INTO mediciones (objetivo_id, periodo, mes, valor, observacion) "
                    "VALUES (?,?,?,?,?) "
                    "ON CONFLICT(objetivo_id, periodo) DO UPDATE SET "
                    "valor = excluded.valor, observacion = excluded.observacion, mes = excluded.mes",
                    (obj_id, periodo, indice, float(valor), observacion))
                conn.commit()
                C.limpiar_cache()
                st.success(f"Medición guardada: {obj_id} · {periodo} = {valor:.2f} {par['unidad']}")
            except Exception as exc:
                st.error(f"No se pudo guardar: {exc}")

# ---------------------------------------------------------------------------
with tab2:
    etiqueta = st.selectbox("Objetivo a editar", list(etiquetas.keys()), key="editar")
    obj_id = etiquetas[etiqueta]
    par = C.parametros(obj_id)
    serie = C.cargar_mediciones(obj_id)[["periodo", "mes", "valor", "observacion"]]

    st.markdown(f'<div class="cita">{par["objetivo"]}</div>', unsafe_allow_html=True)
    editado = st.data_editor(
        serie, use_container_width=True, hide_index=True, num_rows="dynamic",
        column_config={
            "periodo": st.column_config.TextColumn("Periodo", required=True),
            "mes": st.column_config.NumberColumn("Mes del plan", min_value=1, step=1),
            "valor": st.column_config.NumberColumn(f"Valor ({par['unidad']})", format="%.2f"),
            "observacion": st.column_config.TextColumn("Observación"),
        })

    if st.button("Guardar cambios de la serie", type="primary"):
        try:
            conn.execute("DELETE FROM mediciones WHERE objetivo_id = ?", (obj_id,))
            conn.executemany(
                "INSERT INTO mediciones (objetivo_id, periodo, mes, valor, observacion) "
                "VALUES (?,?,?,?,?)",
                [(obj_id, r["periodo"], int(r["mes"]), float(r["valor"]),
                  r["observacion"] if pd.notna(r["observacion"]) else "")
                 for _, r in editado.iterrows() if pd.notna(r["valor"])])
            conn.commit()
            C.limpiar_cache()
            st.success("Serie actualizada.")
            st.rerun()
        except Exception as exc:
            st.error(f"No se pudo guardar: {exc}")

    st.plotly_chart(C.grafico_tendencia(obj_id, alto=320), use_container_width=True)

# ---------------------------------------------------------------------------
with tab3:
    st.markdown("#### Importar mediciones desde CSV")
    st.caption("Columnas requeridas: `objetivo_id`, `periodo` (AAAA-MM), `valor`. "
               "Opcional: `observacion`. Las filas existentes se reemplazan.")
    archivo = st.file_uploader("Archivo CSV", type=["csv"])
    if archivo is not None:
        try:
            nuevo = pd.read_csv(archivo)
            faltan = {"objetivo_id", "periodo", "valor"} - set(nuevo.columns)
            if faltan:
                st.error(f"Faltan columnas: {', '.join(sorted(faltan))}")
            else:
                st.dataframe(nuevo.head(12), use_container_width=True, hide_index=True)
                if st.button(f"Importar {len(nuevo)} filas", type="primary"):
                    for _, r in nuevo.iterrows():
                        anio, mes = str(r["periodo"]).split("-")
                        indice = ((int(anio) - D.INICIO_PLAN.year) * 12
                                  + int(mes) - D.INICIO_PLAN.month + 1)
                        conn.execute(
                            "INSERT INTO mediciones (objetivo_id, periodo, mes, valor, observacion) "
                            "VALUES (?,?,?,?,?) "
                            "ON CONFLICT(objetivo_id, periodo) DO UPDATE SET "
                            "valor = excluded.valor, mes = excluded.mes",
                            (r["objetivo_id"], r["periodo"], indice, float(r["valor"]),
                             str(r.get("observacion", ""))))
                    conn.commit()
                    C.limpiar_cache()
                    st.success("Importación completada.")
        except Exception as exc:
            st.error(f"No se pudo leer el archivo: {exc}")

    st.divider()
    st.markdown("#### Exportar todo")
    todo = C.cargar_mediciones()
    st.download_button("Descargar todas las mediciones en CSV",
                       todo.to_csv(index=False).encode("utf-8-sig"),
                       file_name="mediciones_cmi_tecnocyclo.csv", mime="text/csv")

    st.divider()
    st.markdown("#### Vaciar mediciones")
    st.caption("Borra todas las series para empezar con datos reales. "
               "El contenido estratégico (objetivos, tablero, POA) se conserva.")
    if st.checkbox("Confirmo que quiero borrar todas las mediciones"):
        if st.button("Vaciar mediciones", type="secondary"):
            conn.execute("DELETE FROM mediciones")
            conn.commit()
            C.limpiar_cache()
            st.success("Mediciones eliminadas.")

C.pie_pagina()
