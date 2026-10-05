# ============================================================================
# DATOS DEL CUADRO DE MANDO INTEGRAL - TECNOCYCLO S.A.
# Fuente: Alvarado Cabrera, P. E. (2024). "Direccionamiento Estratégico y
#         Cuadro de Mando Integral aplicado en la empresa Tecnocyclo S.A."
#         Universidad del Azuay, Facultad de Ciencia y Tecnología.
#
# Todo el contenido estratégico (objetivos, KPIs, tablero de control,
# presupuestos, POA) proviene de la tesis. Las MEDICIONES mensuales son
# una serie de seguimiento de demostración: sustitúyelas por las reales
# desde la página "Gestión de mediciones" o editando cmi.db.
# ============================================================================

from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date

# ---------------------------------------------------------------------------
# IDENTIDAD ESTRATÉGICA
# ---------------------------------------------------------------------------

EMPRESA = {
    "nombre": "Tecnocyclo S.A.",
    "sector": "Metalmecánica · partes y piezas para motocicletas y vehículos",
    "ciudad": "Cuenca, Ecuador",
    "fundacion": 1992,
    "giro_actual_desde": 2018,
    "participacion_mercado": 12.0,  # % del mercado automotriz ecuatoriano (cap. I)
    "horizonte": "2024 - 2028 (5 años)",
}

VISION = (
    "Tecnocyclo aspira a constituirse en un horizonte de cinco años como una empresa líder "
    "en el sector de soluciones metalmecánicas atendiendo principalmente al mercado "
    "motopartista del Ecuador; comprometidos con la plena satisfacción de requisitos y "
    "necesidades de la industria metalmecánica, generando valor agregado en nuestros "
    "productos y servicios, con altos estándares de calidad y constante innovación en el "
    "proceso productivo, con el fin de aumentar la participación en el mercado nacional y "
    "fomentar la expansión de la organización."
)

MISION = (
    "Somos una empresa dedicada a proporcionar soluciones metalmecánicas, especializada en "
    "la fabricación de partes y piezas para motocicletas. Nuestra misión se centra en "
    "maximizar el valor percibido por nuestros clientes, generando relaciones beneficiosas "
    "para ambas partes, mediante la determinación de requerimientos de nuestros clientes, "
    "respaldado por personal altamente capacitado, tecnología de punta, procesos productivos "
    "eficientes y manteniendo altos estándares de calidad."
)

ESTRATEGIA = (
    "La empresa Tecnocyclo S.A. fundamentará primordialmente su estrategia empresarial en la "
    "excelencia de la calidad de sus productos y servicios, con el objetivo de satisfacer las "
    "necesidades y requerimientos de sus clientes. Este enfoque estratégico se respaldará "
    "mediante la implementación de factores clave, tales como el establecimiento de precios "
    "competitivos, capacidad de respuesta frente a contingencias y la constante innovación en "
    "procesos, equipos y maquinaria."
)

FUERZA_IMPULSORA = "Calidad"

FACTORES_CLAVE = [
    {"nombre": "Calidad", "orden": 1, "puntaje": 6, "tipo": "Fuerza impulsora"},
    {"nombre": "Precio competitivo", "orden": 2, "puntaje": 3, "tipo": "Factor clave de éxito"},
    {"nombre": "Innovación", "orden": 3, "puntaje": 3, "tipo": "Factor clave de éxito"},
    {"nombre": "Capacidad de respuesta", "orden": 4, "puntaje": 3, "tipo": "Factor clave de éxito"},
    {"nombre": "Fidelización de clientes", "orden": 5, "puntaje": 2, "tipo": "Factor estratégico"},
    {"nombre": "Relación con proveedores", "orden": 6, "puntaje": 2, "tipo": "Factor estratégico"},
    {"nombre": "Capacitación al personal", "orden": 7, "puntaje": 2, "tipo": "Factor estratégico"},
]

VALORES = [
    ("Trabajo en equipo", "Fomentamos el respeto y la colaboración de todos los integrantes de la organización para lograr un objetivo en común."),
    ("Integridad", "Actuamos con integridad en todas nuestras operaciones, manteniendo altos estándares éticos y cumpliendo con todas las leyes y regulaciones."),
    ("Calidad", "Buscamos satisfacer las necesidades del cliente ofreciendo productos que cumplan con todos los estándares de calidad vigentes en el mercado."),
    ("Innovación", "Promovemos la innovación constante de nuestros procesos y productos para adaptarnos a las necesidades cambiantes del mercado."),
    ("Desarrollo y crecimiento del personal", "Invertimos en el desarrollo personal y profesional de todos los miembros de la organización."),
]

# ---------------------------------------------------------------------------
# PERSPECTIVAS DEL CMI  (orden de abajo hacia arriba en el mapa estratégico)
# Paleta validada para daltonismo (ΔE CVD y visión normal, modo claro y oscuro).
# ---------------------------------------------------------------------------

PERSPECTIVAS = [
    {
        "id": "financiera",
        "nombre": "Economía y finanzas",
        "nivel": 4,
        "color": "#2a78d6",
        "color_dark": "#3987e5",
        "icono": ":material/payments:",
        "definicion": "Indica el desempeño financiero que se pretende obtener con la implementación de la estrategia empresarial.",
    },
    {
        "id": "clientes",
        "nombre": "Cliente y otros stakeholders",
        "nivel": 3,
        "color": "#e87ba4",
        "color_dark": "#d55181",
        "icono": ":material/groups:",
        "definicion": "Señala el cumplimiento de las necesidades de los clientes y del segmento de mercado en el que participa la organización.",
    },
    {
        "id": "procesos",
        "nombre": "Procesos internos",
        "nivel": 2,
        "color": "#008300",
        "color_dark": "#008300",
        "icono": ":material/precision_manufacturing:",
        "definicion": "Indica el control y la mejora continua de los procesos internos, referidos a calidad, producción, costos y tiempo.",
    },
    {
        "id": "aprendizaje",
        "nombre": "Aprendizaje y crecimiento",
        "nivel": 1,
        "color": "#eda100",
        "color_dark": "#c98500",
        "icono": ":material/school:",
        "definicion": "Señala las habilidades y herramientas necesarias para que el personal potencie la capacidad de aprender y crecer.",
    },
]

PERSP_POR_ID = {p["id"]: p for p in PERSPECTIVAS}

# ---------------------------------------------------------------------------
# TABLERO DE CONTROL  (Tabla 10 de la tesis)
# tipo de KPI:
#   "incremento" -> se avanza desde una línea base hacia una meta mayor
#   "limite"     -> el indicador debe mantenerse por DEBAJO del límite
# ---------------------------------------------------------------------------


@dataclass
class Objetivo:
    id: str
    perspectiva: str
    tema_critico: str
    asunto_critico: str
    objetivo: str
    kpi: str
    unidad: str
    tipo: str                 # "incremento" | "limite"
    linea_base: float
    meta: float
    meses_horizonte: int
    estrategia: str
    presupuesto: float
    responsable_primario: str
    responsable_apoyo: str
    recursos_personal: str
    recursos_fisicos: str
    evidencia: str
    objetivo_corto_plazo: str
    trimestre_inicio: int
    trimestre_fin: int
    nota: str = ""
    serie: list = field(default_factory=list)   # se rellena desde la BD


TABLERO = [
    Objetivo(
        id="OE1",
        perspectiva="financiera",
        tema_critico="Rentabilidad",
        asunto_critico="El margen de rentabilidad de la compañía es medio-alto",
        objetivo="Aumentar el margen de rentabilidad de la organización en al menos 10 % en un horizonte temporal de cinco años",
        kpi="Porcentaje de margen de rentabilidad",
        unidad="%",
        tipo="incremento",
        linea_base=18.0,
        meta=19.8,            # +10 % relativo sobre la línea base
        meses_horizonte=60,
        estrategia="La empresa ha de optimizar procesos y recursos, con el fin de reducir costos y aumentar el margen de rentabilidad.",
        presupuesto=9000.00,
        responsable_primario="Gerente general · Jefe comercial · Gerente de producción",
        responsable_apoyo="Asesor estratégico",
        recursos_personal="Gerente general, jefe comercial, gerente de producción",
        recursos_fisicos="Computador, mobiliario de oficina",
        evidencia="Incremento del margen de rentabilidad",
        objetivo_corto_plazo="Aumentar el margen de rentabilidad de la empresa al menos en un 2 % el próximo año",
        trimestre_inicio=1,
        trimestre_fin=20,
        nota="La tesis no publica el margen inicial; la línea base de 18 % es un valor editable de referencia. La meta se interpreta como +10 % relativo.",
    ),
    Objetivo(
        id="OE2",
        perspectiva="clientes",
        tema_critico="Adquisición y retención de clientes",
        asunto_critico="Los productos cumplen con los estándares de calidad internacionales solicitados por las marcas y/o clientes",
        objetivo="Mantener el índice de satisfacción del cliente en al menos un 80 % en los próximos tres años",
        kpi="Porcentaje de satisfacción del cliente",
        unidad="%",
        tipo="incremento",
        linea_base=54.0,
        meta=80.0,
        meses_horizonte=36,
        estrategia="La organización ha de implementar un sistema de seguimiento al cliente, donde se tome en cuenta la retroalimentación del mismo, garantizando así una mejora continua en la calidad del servicio o producto.",
        presupuesto=3500.00,
        responsable_primario="Jefe comercial · Gerente de producción",
        responsable_apoyo="Asesor estratégico",
        recursos_personal="Jefe comercial, gerente de producción",
        recursos_fisicos="Computador, mobiliario de oficina",
        evidencia="Aumento del índice de satisfacción del cliente",
        objetivo_corto_plazo="Aumentar la satisfacción del cliente en al menos 26 % en el próximo año",
        trimestre_inicio=1,
        trimestre_fin=12,
        nota="La línea base de 54 % se deduce de la propia tesis: el objetivo a corto plazo pide +26 puntos para llegar al 80 %.",
    ),
    Objetivo(
        id="OE3",
        perspectiva="clientes",
        tema_critico="Precio",
        asunto_critico="El precio establecido por la empresa es competitivo",
        objetivo="Ampliar el portafolio de clientes de la empresa Tecnocyclo en al menos un 30 % en los próximos tres años",
        kpi="Porcentaje de nuevos clientes",
        unidad="% acumulado",
        tipo="incremento",
        linea_base=0.0,
        meta=30.0,
        meses_horizonte=36,
        estrategia="Se debe gestionar e implementar estrategias de precios diferenciados para penetrar en nuevos mercados y atraer potenciales nuevos clientes.",
        presupuesto=2500.00,
        responsable_primario="Jefe comercial · Asesor comercial",
        responsable_apoyo="Asesor estratégico",
        recursos_personal="Jefe comercial, asesor comercial",
        recursos_fisicos="Computador, mobiliario de oficina",
        evidencia="Incremento del portafolio de clientes",
        objetivo_corto_plazo="Ampliar el portafolio de clientes en al menos un 10 % en el próximo año",
        trimestre_inicio=1,
        trimestre_fin=12,
        nota="Discrepancia en la tesis: la Tabla 12 fija 10 % para el primer año y el POA (Tabla 13) indica 8 %.",
    ),
    Objetivo(
        id="OE4",
        perspectiva="procesos",
        tema_critico="Calidad",
        asunto_critico="Los productos cumplen con los estándares de calidad internacionales solicitados por las marcas y/o clientes",
        objetivo="Mantener el índice de producto no conforme por debajo del 10 % con respecto a la producción total en los próximos 3 años",
        kpi="Porcentaje de producto no conforme",
        unidad="%",
        tipo="limite",
        linea_base=0.43,
        meta=10.0,
        meses_horizonte=36,
        estrategia="Se ha de implementar certificaciones internacionales y auditorías regulares a proveedores con el fin de garantizar la disminución de producto no conforme de toda la organización.",
        presupuesto=15000.00,
        responsable_primario="Gerente de producción",
        responsable_apoyo="Asesor estratégico",
        recursos_personal="Gerente de producción",
        recursos_fisicos="Computador, mobiliario de oficina, instrumentos de medición y verificación",
        evidencia="Disminución del índice de producto no conforme",
        objetivo_corto_plazo="Disminuir el producto no conforme de producción en un mínimo de 3 % en un horizonte de un año",
        trimestre_inicio=1,
        trimestre_fin=12,
        nota="Línea base real del capítulo I: 0,43 % de producto no conforme y 0,57 % de reproceso. El límite del 10 % es holgado; el tablero añade una alerta interna al 1 %.",
    ),
    Objetivo(
        id="OE5",
        perspectiva="procesos",
        tema_critico="Diseño y desarrollo de productos",
        asunto_critico="La empresa cuenta con un nuevo departamento de investigación, desarrollo e innovación",
        objetivo="Ampliar el portafolio de productos en al menos un 50 % de productos nuevos en un horizonte de tiempo de tres años",
        kpi="Porcentaje de nuevos productos",
        unidad="% acumulado",
        tipo="incremento",
        linea_base=0.0,
        meta=50.0,
        meses_horizonte=36,
        estrategia="Tecnocyclo ha de implementar una política de innovación y desarrollo de productos, con el principal objetivo de ampliar nuestro portafolio de productos.",
        presupuesto=6000.00,
        responsable_primario="Gerente general · Gerente de producción",
        responsable_apoyo="Asesor estratégico",
        recursos_personal="Gerente general, gerente de producción",
        recursos_fisicos="Computador, mobiliario de oficina",
        evidencia="Incremento del portafolio de productos ampliado",
        objetivo_corto_plazo="Ampliar el portafolio de productos en al menos un 8 % de productos nuevos en un horizonte de un año",
        trimestre_inicio=1,
        trimestre_fin=12,
        nota="Discrepancia en la tesis: la Tabla 8 y el tablero fijan 50 % y la Tabla 12 menciona 40 %.",
    ),
    Objetivo(
        id="OE6",
        perspectiva="procesos",
        tema_critico="Responsabilidad social",
        asunto_critico="La organización carece de los procesos formales de capacitación, socialización y comunicación necesarios para abordar de manera integral los fundamentos y alcances de la responsabilidad social empresarial",
        objetivo="Implementar un departamento enfocado en responsabilidad social empresarial en un horizonte de tiempo de tres años",
        kpi="Avance de implementación del departamento de RSE",
        unidad="% de avance",
        tipo="incremento",
        linea_base=0.0,
        meta=100.0,
        meses_horizonte=36,
        estrategia="Es necesario mantener un cumplimiento total en temas de responsabilidad social en el corto, mediano y largo plazo.",
        presupuesto=4200.00,
        responsable_primario="Gerente general · Gerente administrativo-financiero · Contador",
        responsable_apoyo="Asesor estratégico",
        recursos_personal="Gerente general, gerente administrativo-financiero, contador",
        recursos_fisicos="Computador, mobiliario de oficina",
        evidencia="Departamento de Responsabilidad Social Empresarial",
        objetivo_corto_plazo="Elaborar un proyecto de factibilidad de la implementación del Departamento de RSE en el primer trimestre del año",
        trimestre_inicio=1,
        trimestre_fin=12,
        nota="El KPI de la tesis es un hito binario (departamento establecido al final de los tres años); aquí se mide como porcentaje de avance para poder darle seguimiento.",
    ),
    Objetivo(
        id="OE7",
        perspectiva="aprendizaje",
        tema_critico="Capital humano",
        asunto_critico="La organización carece de los procesos formales de capacitación, socialización y comunicación necesarios para abordar de manera integral los fundamentos y alcances de la responsabilidad social empresarial",
        objetivo="Mantener al personal capacitado mediante el cumplimiento de al menos el 95 % del plan de capacitación de la organización en un horizonte de tiempo de tres años",
        kpi="Porcentaje de cumplimiento del plan de capacitación",
        unidad="%",
        tipo="incremento",
        linea_base=70.0,
        meta=95.0,
        meses_horizonte=36,
        estrategia="La empresa dispone de personal interno y/o externo encargado de impartir las capacitaciones, así como de realizar evaluaciones teórico-prácticas para garantizar que el personal adquiera y comprenda el conocimiento sobre el tema.",
        presupuesto=3000.00,
        responsable_primario="Gerente general · Coordinador de Talento Humano",
        responsable_apoyo="Asesor estratégico",
        recursos_personal="Gerente general, coordinador de Talento Humano",
        recursos_fisicos="Computador, mobiliario de oficina",
        evidencia="Personal capacitado",
        objetivo_corto_plazo="Actualizar el plan de capacitación con los nuevos requerimientos del personal semestralmente",
        trimestre_inicio=1,
        trimestre_fin=12,
        nota="La tesis no publica el cumplimiento inicial; la línea base de 70 % es un valor editable de referencia.",
    ),
]

OBJ_POR_ID = {o.id: o for o in TABLERO}

PRESUPUESTO_PLAN = sum(o.presupuesto for o in TABLERO)   # 43 200,00 USD

# ---------------------------------------------------------------------------
# RELACIONES CAUSA-EFECTO DEL MAPA ESTRATÉGICO (Ilustración 6)
# ---------------------------------------------------------------------------

RELACIONES = [
    ("OE7", "OE4"),
    ("OE7", "OE5"),
    ("OE7", "OE6"),
    ("OE4", "OE2"),
    ("OE5", "OE3"),
    ("OE6", "OE2"),
    ("OE2", "OE1"),
    ("OE3", "OE1"),
]

# ---------------------------------------------------------------------------
# PLAN OPERATIVO ANUAL (Tabla 13)
# ---------------------------------------------------------------------------

POA = [
    {
        "id": "A1", "objetivo": "OE1",
        "accion": "Levantamiento de oportunidades de optimización en la estructura del costo de producción y precio de venta",
        "personal": "Gerente de producción, analista de producción",
        "fisicos": "Computadora, mobiliario de oficina",
        "presupuesto": 200.00, "primario": "Gerente general", "apoyo": "—",
        "evidencia": "Aumento del margen de rentabilidad",
        "mes_inicio": 1, "mes_fin": 4,
    },
    {
        "id": "A2", "objetivo": "OE4",
        "accion": "Elaboración de un plan de acciones correctivas para el corto plazo con el objetivo de disminuir el porcentaje de producto no conforme",
        "personal": "Gerente de producción, supervisor de tecnología",
        "fisicos": "Computadora, mobiliario de oficina",
        "presupuesto": 250.00, "primario": "Gerente general", "apoyo": "—",
        "evidencia": "Reducción del índice de producto no conforme",
        "mes_inicio": 2, "mes_fin": 6,
    },
    {
        "id": "A3", "objetivo": "OE2",
        "accion": "Contratación de una empresa consultora externa que nos permita ejecutar acciones de fidelización y satisfacción de clientes y stakeholders",
        "personal": "Personal contratado",
        "fisicos": "Equipos y herramientas del personal contratado",
        "presupuesto": 1500.00, "primario": "Gerente general", "apoyo": "Personal contratado",
        "evidencia": "Aumento del índice de satisfacción del cliente",
        "mes_inicio": 3, "mes_fin": 10,
    },
    {
        "id": "A4", "objetivo": "OE3",
        "accion": "Elaboración de un estudio de mercado que nos permita identificar potenciales clientes nuevos",
        "personal": "Jefe de marketing, jefe comercial",
        "fisicos": "Computadora, mobiliario de oficina",
        "presupuesto": 250.00, "primario": "Gerente general", "apoyo": "—",
        "evidencia": "Aumento del portafolio de clientes",
        "mes_inicio": 2, "mes_fin": 7,
    },
    {
        "id": "A5", "objetivo": "OE5",
        "accion": "Contratación de una empresa consultora externa para implementar tecnologías en I+D con el fin de ofertar nuevos productos y/o servicios",
        "personal": "Personal contratado",
        "fisicos": "Equipos y herramientas del personal contratado",
        "presupuesto": 1200.00, "primario": "Gerente general", "apoyo": "Personal contratado",
        "evidencia": "Aumento de portafolio de productos",
        "mes_inicio": 4, "mes_fin": 12,
    },
    {
        "id": "A6", "objetivo": "OE7",
        "accion": "Implementación y ejecución del plan de capacitación integral interno y externo de la organización",
        "personal": "Coordinador de Talento Humano",
        "fisicos": "Computadora, mobiliario de oficina",
        "presupuesto": 650.00, "primario": "Gerente general", "apoyo": "—",
        "evidencia": "Cumplimiento del plan de capacitación",
        "mes_inicio": 1, "mes_fin": 12,
    },
    {
        "id": "A7", "objetivo": "OE6",
        "accion": "Recopilación de información financiera e identificación de costos y beneficios asociados a la creación del departamento",
        "personal": "Gerente administrativo-financiero, gerente de producción, contador",
        "fisicos": "Computadora, mobiliario de oficina",
        "presupuesto": 300.00, "primario": "Gerente general", "apoyo": "Personal contratado",
        "evidencia": "Proyecto de factibilidad del Departamento de RSE",
        "mes_inicio": 1, "mes_fin": 3,
    },
]

PRESUPUESTO_POA = sum(a["presupuesto"] for a in POA)   # 4 350,00 USD

# ---------------------------------------------------------------------------
# SERIE DE SEGUIMIENTO DE DEMOSTRACIÓN
# Determinista (sin random): curva de avance con estacionalidad suave.
# ---------------------------------------------------------------------------

INICIO_PLAN = date(2024, 1, 1)
MESES_SEGUIMIENTO = 33          # ene-2024 .. sep-2026


def etiquetas_meses(n: int = MESES_SEGUIMIENTO) -> list[str]:
    """Devuelve ['2024-01', '2024-02', ...] para n meses desde el inicio del plan."""
    out = []
    y, m = INICIO_PLAN.year, INICIO_PLAN.month
    for _ in range(n):
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m == 13:
            m, y = 1, y + 1
    return out


def _curva(base: float, meta: float, mes: int, horizonte: int,
           ruido: float, fase: float, retraso: float = 1.0) -> float:
    """Avance tipo S hacia la meta, con una oscilación mensual reproducible.

    retraso < 1 -> el objetivo va por detrás de lo planificado.
    """
    t = min(mes / horizonte, 1.0)
    s = 1 - math.exp(-3.2 * t)              # avance con arranque rápido y meseta
    valor = base + (meta - base) * s * retraso
    valor += ruido * math.sin((mes + fase) * 1.05)
    return round(valor, 2)


# ritmo real de cada objetivo frente a lo planificado (1.0 = en plan)
_PERFIL = {
    "OE1": dict(ruido=0.22, fase=0.0, retraso=0.93),
    "OE2": dict(ruido=1.60, fase=1.7, retraso=0.97),
    "OE3": dict(ruido=0.70, fase=0.4, retraso=0.86),
    "OE4": dict(ruido=0.00, fase=0.0, retraso=1.00),   # se trata aparte
    "OE5": dict(ruido=0.90, fase=2.3, retraso=1.04),
    "OE6": dict(ruido=1.40, fase=0.9, retraso=0.72),
    "OE7": dict(ruido=1.80, fase=1.2, retraso=0.99),
}


def serie_demo(obj: Objetivo, n: int = MESES_SEGUIMIENTO) -> list[float]:
    """Serie mensual de demostración para un objetivo."""
    if obj.id == "OE4":
        # producto no conforme: parte de 0,43 % y mejora lentamente
        return [
            round(max(0.10, 0.43 - 0.004 * m + 0.13 * math.sin(m * 0.9)
                      + (0.35 if m in (7, 8, 19) else 0.0)), 2)
            for m in range(1, n + 1)
        ]
    p = _PERFIL[obj.id]
    return [_curva(obj.linea_base, obj.meta, m, obj.meses_horizonte, **p)
            for m in range(1, n + 1)]


# ---------------------------------------------------------------------------
# CÁLCULO DE CUMPLIMIENTO Y SEMÁFORO
# ---------------------------------------------------------------------------

UMBRAL_VERDE = 0.95
UMBRAL_AMBAR = 0.80

ESTADOS = {
    "verde":  {"etiqueta": "En meta",     "color": "#0ca30c", "icono": "●"},
    "ambar":  {"etiqueta": "En riesgo",   "color": "#fab219", "icono": "◐"},
    "rojo":   {"etiqueta": "Fuera de meta", "color": "#d03b3b", "icono": "○"},
}


def meta_esperada_v(tipo: str, linea_base: float, meta: float,
                    meses_horizonte: int, mes: int) -> float:
    """Valor que debería alcanzarse en el mes `mes` (avance lineal)."""
    if tipo == "limite":
        return meta
    t = min(mes / meses_horizonte, 1.0) if meses_horizonte else 1.0
    return linea_base + (meta - linea_base) * t


def meta_esperada(obj: Objetivo, mes: int) -> float:
    return meta_esperada_v(obj.tipo, obj.linea_base, obj.meta, obj.meses_horizonte, mes)


def evaluar_v(tipo: str, linea_base: float, meta: float, meses_horizonte: int,
              valor: float, mes: int) -> dict:
    """Avance, cumplimiento frente a lo esperado y semáforo, a partir de valores sueltos.

    Es la única función de cálculo: las páginas la alimentan con los parámetros
    almacenados en cmi.db, de modo que editar una meta recalcula todo el tablero.
    """
    esperado = meta_esperada_v(tipo, linea_base, meta, meses_horizonte, mes)

    if tipo == "limite":
        avance = 100.0 if valor <= meta else round(meta / valor * 100, 1)
        avance_plan = 100.0
        ratio = 1.0 if valor <= meta else (meta / valor if valor else 1.0)
    else:
        rango = meta - linea_base
        avance = round((valor - linea_base) / rango * 100, 1) if rango else 0.0
        avance_plan = round((esperado - linea_base) / rango * 100, 1) if rango else 0.0
        ratio = (avance / avance_plan) if avance_plan > 0 else 1.0

    estado = "verde" if ratio >= UMBRAL_VERDE else ("ambar" if ratio >= UMBRAL_AMBAR else "rojo")
    return {
        "valor": valor,
        "esperado": round(esperado, 2),
        "avance": avance,
        "avance_plan": avance_plan,
        "ratio": round(ratio * 100, 1),
        "estado": estado,
        "estado_etiqueta": ESTADOS[estado]["etiqueta"],
        "color": ESTADOS[estado]["color"],
    }


def evaluar(obj: Objetivo, valor: float, mes: int) -> dict:
    """Compatibilidad: evalúa usando los parámetros del objetivo en código."""
    return evaluar_v(obj.tipo, obj.linea_base, obj.meta, obj.meses_horizonte, valor, mes)


FUENTE = (
    "Alvarado Cabrera, P. E. (2024). Direccionamiento Estratégico y Cuadro de Mando Integral "
    "aplicado en la empresa Tecnocyclo S.A. Universidad del Azuay, Facultad de Ciencia y Tecnología."
)
