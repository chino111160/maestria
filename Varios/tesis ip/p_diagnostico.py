# ============================================================================
# DIAGNÓSTICO Y PARÁMETROS
# Metas y líneas base editables, verificaciones de calidad de datos y
# las fórmulas con las que se calcula cada número del tablero.
# ============================================================================

from datetime import date

import pandas as pd
import streamlit as st

import comun as C
import datos_cmi as D

C.aplicar_estilo()

st.markdown("## Diagnóstico y parámetros")
st.caption("Un cuadro de mando sólo vale lo que valen sus datos y sus metas. "
           "Aquí se editan los parámetros del cálculo, se auditan las fórmulas y se "
           "revisa el estado de la base.")

conn = C.conectar()
df = C.cargar_objetivos()

tab1, tab2, tab3 = st.tabs(["Parámetros del cálculo", "Diagnóstico de la base", "Fórmulas"])

# ===========================================================================
# 1 · PARÁMETROS
# ===========================================================================
with tab1:
    st.markdown("#### Metas, líneas base y horizontes")
    st.caption("Todo el tablero se recalcula con estos valores. Los de la tesis están "
               "cargados por defecto; dos líneas base son estimaciones de referencia "
               "porque el documento no las publica.")

    editable = df[["id", "perspectiva", "kpi", "unidad", "tipo", "linea_base", "meta",
                   "meses_horizonte", "presupuesto"]].copy()
    editable.columns = ["ID", "Perspectiva", "Indicador", "Unidad", "Tipo",
                        "Línea base", "Meta", "Horizonte (meses)", "Presupuesto"]

    edicion = st.data_editor(
        editable, use_container_width=True, hide_index=True, key="editor_parametros",
        disabled=["ID", "Perspectiva", "Indicador", "Unidad"],
        column_config={
            "Tipo": st.column_config.SelectboxColumn(
                "Tipo", options=["incremento", "limite"], required=True,
                help="incremento: se avanza de la línea base hacia una meta mayor. "
                     "limite: el indicador debe mantenerse por debajo de la meta."),
            "Línea base": st.column_config.NumberColumn(format="%.2f"),
            "Meta": st.column_config.NumberColumn(format="%.2f"),
            "Horizonte (meses)": st.column_config.NumberColumn(min_value=1, step=1, format="%d"),
            "Presupuesto": st.column_config.NumberColumn(min_value=0.0, format="$ %.2f"),
        })

    c1, c2 = st.columns([1, 3])
    with c1:
        if st.button("Guardar parámetros", type="primary", use_container_width=True):
            problemas = []
            for _, r in edicion.iterrows():
                if r["Tipo"] == "incremento" and r["Meta"] <= r["Línea base"]:
                    problemas.append(f"{r['ID']}: en un objetivo de incremento la meta "
                                     f"debe superar la línea base.")
                if int(r["Horizonte (meses)"]) < 1:
                    problemas.append(f"{r['ID']}: el horizonte debe ser de al menos un mes.")
            if problemas:
                for p in problemas:
                    st.error(p, icon=":material/error:")
            else:
                for _, r in edicion.iterrows():
                    conn.execute(
                        "UPDATE objetivos SET tipo=?, linea_base=?, meta=?, "
                        "meses_horizonte=?, presupuesto=? WHERE id=?",
                        (r["Tipo"], float(r["Línea base"]), float(r["Meta"]),
                         int(r["Horizonte (meses)"]), float(r["Presupuesto"]), r["ID"]))
                conn.commit()
                C.limpiar_cache()
                st.success("Parámetros guardados. El tablero completo se recalculó.")
                st.rerun()
    with c2:
        if st.button("Restablecer los valores de la tesis", use_container_width=True):
            for o in D.TABLERO:
                conn.execute(
                    "UPDATE objetivos SET tipo=?, linea_base=?, meta=?, "
                    "meses_horizonte=?, presupuesto=? WHERE id=?",
                    (o.tipo, o.linea_base, o.meta, o.meses_horizonte, o.presupuesto, o.id))
            conn.commit()
            C.limpiar_cache()
            st.success("Parámetros restablecidos a los valores del documento original.")
            st.rerun()

    st.divider()
    st.markdown("#### Efecto de los parámetros sobre el semáforo")
    simul = df[["id", "kpi", "valor_actual", "esperado", "meta", "avance",
                "avance_plan", "ratio", "estado_etiqueta"]].copy()
    simul.columns = ["ID", "Indicador", "Valor actual", "Valor esperado hoy", "Meta",
                     "Avance %", "Plan %", "Cumplimiento del plan %", "Estado"]
    st.dataframe(simul, use_container_width=True, hide_index=True,
                 column_config={c: st.column_config.NumberColumn(format="%.2f")
                                for c in ["Valor actual", "Valor esperado hoy", "Meta",
                                          "Avance %", "Plan %", "Cumplimiento del plan %"]})

    desviados = df[df["nota"].fillna("").str.len() > 0]
    if not desviados.empty:
        st.markdown("#### Notas sobre el origen de cada parámetro")
        for _, r in desviados.iterrows():
            st.markdown(f'<div class="nota"><b>{r["id"]}</b> — {r["nota"]}</div>',
                        unsafe_allow_html=True)

# ===========================================================================
# 2 · DIAGNÓSTICO
# ===========================================================================
with tab2:
    st.markdown("#### Verificaciones sobre cmi.db")
    st.caption("Se ejecutan cada vez que se abre esta página.")

    hallazgos = []

    # -- mediciones de demostración todavía cargadas
    n_demo = C.q("SELECT COUNT(*) n FROM mediciones WHERE observacion = 'demo'")["n"].iloc[0]
    n_total = C.q("SELECT COUNT(*) n FROM mediciones")["n"].iloc[0]
    if n_demo:
        hallazgos.append((
            "warning",
            f"{n_demo} de {n_total} mediciones siguen marcadas como `demo`. El contenido "
            "estratégico es el de la tesis, pero las series son de demostración: "
            "sustitúyelas en «Gestión de mediciones» antes de presentar resultados."))

    # -- objetivos sin ninguna medición
    sin = C.q("""SELECT o.id, o.kpi FROM objetivos o
                 LEFT JOIN mediciones m ON m.objetivo_id = o.id
                 WHERE m.id IS NULL""")
    if not sin.empty:
        hallazgos.append(("error", "Sin ninguna medición registrada: "
                          + ", ".join(f"{r['id']} ({r['kpi']})" for _, r in sin.iterrows())))

    # -- huecos en la serie mensual
    huecos = []
    for oid in df["id"]:
        meses = C.q("SELECT mes FROM mediciones WHERE objetivo_id = ? ORDER BY mes",
                    (oid,))["mes"].tolist()
        if len(meses) > 1:
            faltan = sorted(set(range(min(meses), max(meses) + 1)) - set(meses))
            if faltan:
                huecos.append(f"{oid}: {len(faltan)} mes(es) sin dato entre "
                              f"{min(meses)} y {max(meses)}")
    if huecos:
        hallazgos.append(("warning", "Series con huecos — " + " · ".join(huecos)))

    # -- desactualización del corte
    ultimo_mes = int(df["mes"].dropna().max()) if df["mes"].notna().any() else 0
    ultimo_periodo = df["periodo"].dropna().max() if df["periodo"].notna().any() else "—"
    hoy = date.today()
    meses_desde_inicio = ((hoy.year - D.INICIO_PLAN.year) * 12
                          + hoy.month - D.INICIO_PLAN.month + 1)
    atraso = meses_desde_inicio - ultimo_mes
    if atraso >= 2:
        hallazgos.append(("warning", f"La última medición corresponde a {ultimo_periodo} "
                                     f"(mes {ultimo_mes}); hoy corresponde el mes "
                                     f"{meses_desde_inicio}. Hay {atraso} mes(es) de atraso "
                                     "en el registro."))

    # -- valores fuera de rango para indicadores porcentuales
    fuera = C.q("""SELECT m.objetivo_id, COUNT(*) n
                   FROM mediciones m JOIN objetivos o ON o.id = m.objetivo_id
                   WHERE o.unidad LIKE '%\\%%' ESCAPE '\\'
                     AND (m.valor < 0 OR m.valor > 100)
                   GROUP BY m.objetivo_id""")
    if not fuera.empty:
        hallazgos.append(("error", "Mediciones porcentuales fuera del rango 0–100: "
                          + ", ".join(f"{r['objetivo_id']} ({r['n']})"
                                      for _, r in fuera.iterrows())))

    # -- coherencia meta / línea base
    incoh = df[(df["tipo"] == "incremento") & (df["meta"] <= df["linea_base"])]
    if not incoh.empty:
        hallazgos.append(("error", "Objetivos de incremento cuya meta no supera la línea base: "
                          + ", ".join(incoh["id"])))

    # -- objetivos sin acción en el POA
    cubiertos = {a["objetivo"] for a in D.POA}
    huerfanos = [i for i in df["id"] if i not in cubiertos]
    if huerfanos:
        hallazgos.append(("info", "Sin acción asignada en el Plan Operativo Anual: "
                          + ", ".join(huerfanos)))

    # -- inconsistencias del documento original
    notas = df[df["nota"].fillna("").str.startswith("Discrepancia")]
    for _, r in notas.iterrows():
        hallazgos.append(("info", f"{r['id']} — {r['nota']}"))

    # -- presupuesto frente al documento
    total = float(df["presupuesto"].sum())
    if abs(total - D.PRESUPUESTO_PLAN) > 0.01:
        hallazgos.append(("info", f"El presupuesto vigente suma {C.fmt_usd(total)}; "
                                  f"el del documento original era "
                                  f"{C.fmt_usd(D.PRESUPUESTO_PLAN)}."))

    if not hallazgos:
        st.success("No se detectaron inconsistencias en las verificaciones aplicadas.",
                   icon=":material/check_circle:")
    for tipo, texto in hallazgos:
        {"error": st.error, "warning": st.warning, "info": st.info}[tipo](
            texto, icon={"error": ":material/error:", "warning": ":material/warning:",
                         "info": ":material/info:"}[tipo])

    st.divider()
    st.markdown("#### Cobertura de los datos")
    cob = C.q("""SELECT m.objetivo_id AS ID, o.kpi AS Indicador,
                        COUNT(*) AS Mediciones, MIN(m.periodo) AS Desde, MAX(m.periodo) AS Hasta,
                        ROUND(MIN(m.valor),2) AS Mínimo, ROUND(MAX(m.valor),2) AS Máximo,
                        ROUND(AVG(m.valor),2) AS Promedio
                 FROM mediciones m JOIN objetivos o ON o.id = m.objetivo_id
                 GROUP BY m.objetivo_id ORDER BY m.objetivo_id""")
    st.dataframe(cob, use_container_width=True, hide_index=True)

    conteos = {t: C.q(f"SELECT COUNT(*) n FROM {t}")["n"].iloc[0]
               for t in ["perspectivas", "objetivos", "mediciones", "relaciones", "poa"]}
    cols = st.columns(len(conteos))
    for col, (tabla, n) in zip(cols, conteos.items()):
        col.metric(tabla.capitalize(), int(n))

# ===========================================================================
# 3 · FÓRMULAS
# ===========================================================================
with tab3:
    st.markdown("#### Cómo se calcula cada número del tablero")

    st.markdown("**1 · Valor esperado a la fecha** — interpolación lineal entre la línea "
                "base y la meta dentro del horizonte del objetivo.")
    st.latex(r"V_{esperado}(m) = B + (M - B)\cdot \min\left(\frac{m}{H},\,1\right)")
    st.caption("B = línea base · M = meta · H = horizonte en meses · m = mes de corte. "
               "En los objetivos de tipo «límite» el valor esperado es siempre la meta.")

    st.markdown("**2 · Avance real y avance planificado**")
    st.latex(r"A_{real} = \frac{V_{actual} - B}{M - B}\times 100 \qquad "
             r"A_{plan} = \frac{V_{esperado} - B}{M - B}\times 100")
    st.caption("En los objetivos de tipo «límite» el avance es 100 % mientras el valor se "
               "mantenga por debajo de la meta, y M / V_actual si la supera.")

    st.markdown("**3 · Cumplimiento del plan y semáforo**")
    st.latex(r"R = \frac{A_{real}}{A_{plan}}")
    st.markdown(
        f"- :green[**{D.ESTADOS['verde']['etiqueta']}**] — R ≥ {D.UMBRAL_VERDE:.0%}\n"
        f"- :orange[**{D.ESTADOS['ambar']['etiqueta']}**] — "
        f"{D.UMBRAL_AMBAR:.0%} ≤ R < {D.UMBRAL_VERDE:.0%}\n"
        f"- :red[**{D.ESTADOS['rojo']['etiqueta']}**] — R < {D.UMBRAL_AMBAR:.0%}")
    st.caption("Se compara contra el avance que correspondería a la fecha, no contra la meta "
               "final: por eso un objetivo a cinco años no aparece en rojo sólo por estar a "
               "medio camino en el año dos.")

    st.divider()
    st.markdown("#### Consultas que alimentan el tablero")
    consultas = {
        "Última medición de cada objetivo (vista vw_ultima_medicion)":
            """SELECT m.objetivo_id, m.periodo, m.mes, m.valor
               FROM mediciones m
               JOIN (SELECT objetivo_id, MAX(mes) AS mx FROM mediciones GROUP BY objetivo_id) u
                 ON u.objetivo_id = m.objetivo_id AND u.mx = m.mes""",
        "Objetivos con su perspectiva y su valor actual":
            """SELECT o.*, p.nombre AS perspectiva, p.nivel, p.color,
                      u.valor AS valor_actual, u.periodo, u.mes
               FROM objetivos o
               JOIN perspectivas p ON p.id = o.perspectiva_id
               LEFT JOIN vw_ultima_medicion u ON u.objetivo_id = o.id
               ORDER BY p.nivel DESC, o.id""",
        "Presupuesto por perspectiva (vista vw_presupuesto_perspectiva)":
            """SELECT p.nombre AS perspectiva, ROUND(SUM(o.presupuesto), 2) AS presupuesto
               FROM objetivos o JOIN perspectivas p ON p.id = o.perspectiva_id
               GROUP BY p.nombre""",
        "Serie mensual de un objetivo":
            """SELECT periodo, mes, valor, observacion
               FROM mediciones WHERE objetivo_id = ? ORDER BY mes""",
        "Relaciones causa-efecto del mapa estratégico":
            """SELECT origen, destino FROM relaciones""",
    }
    for titulo, sql in consultas.items():
        st.markdown(f"**{titulo}**")
        st.code(" ".join(sql.split()), language="sql")

    st.divider()
    st.markdown("#### Modelo de datos")
    esquema = C.q("""SELECT type AS Tipo, name AS Nombre FROM sqlite_master
                     WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%'
                     ORDER BY type, name""")
    st.dataframe(esquema, use_container_width=True, hide_index=True)

C.pie_pagina()
