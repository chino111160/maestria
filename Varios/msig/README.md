# EDCEE - Sistema de Gestión y Visualización del Sector Eléctrico

![Python](https://img.shields.io/badge/Python-3.9%2B-blue) ![Streamlit](https://img.shields.io/badge/Streamlit-Interactive-green) ![SQLite](https://img.shields.io/badge/SQLite-Local%20DB-lightgrey)

> Plataforma interactiva para gestionar, visualizar y analizar datos del sector eléctrico ecuatoriano mediante una base de datos relacional en SQLite.

Este proyecto implementa una solución integral para gestionar, analizar y visualizar información del sector eléctrico ecuatoriano mediante una base de datos relacional en SQLite y una interfaz web interactiva desarrollada con Streamlit.

## Resumen ejecutivo

Este sistema reúne tres capacidades clave:
- gestión de datos operativos y financieros del sector eléctrico;
- visualización interactiva de indicadores mediante dashboards;
- exploración y modelado de la base de datos para comprender sus relaciones.

Su enfoque permite transformar datos dispersos en información útil para análisis, seguimiento y toma de decisiones.

## Tabla de contenido

- [Descripción general](#descripción-general)
- [Funcionalidades principales](#funcionalidades-principales)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Tecnologías utilizadas](#tecnologías-utilizadas)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Ejecución](#ejecución)
- [Base de datos](#base-de-datos)
- [Flujo de uso recomendado](#flujo-de-uso-recomendado)
- [Ejemplo rápido de uso](#ejemplo-rápido-de-uso)

## Descripción general

El sistema permite trabajar con datos relacionados a:
- empresas distribuidoras;
- clientes;
- facturas y pagos;
- consumos de energía;
- incidentes técnicos;
- reclamos;
- empleados;
- medidores;
- tarifas.

Su propósito es facilitar la consulta, el análisis y la gestión de información operativa y financiera en un entorno de distribución y comercialización de energía eléctrica.

## Funcionalidades principales

### 1. Centro de control
Aplicación principal que centraliza la navegación entre los distintos módulos del sistema.

### 2. Dashboard principal
Muestra indicadores y gráficos sobre:
- facturación;
- consumo energético;
- incidentes;
- reclamos;
- clientes destacados.

### 3. Sistema de gestión
Permite registrar y consultar datos desde una interfaz amigable, incluyendo:
- clientes;
- facturas;
- consumos;
- medidores;
- incidentes;
- reclamos;
- pagos.

### 4. Explorador de base de datos
Ofrece herramientas para:
- revisar tablas;
- inspeccionar la estructura de las tablas;
- ejecutar consultas SQL predefinidas o personalizadas;
- generar reportes básicos.

### 5. Modelo relacional
Presenta el esquema de la base de datos con:
- definición de tablas;
- relaciones entre entidades;
- diagrama entidad-relación;
- SQL DDL.

## Estructura del proyecto

- `centro_control.py`: punto de entrada con navegación entre páginas.
- `dashboard_bd.py`: dashboard principal con métricas y gráficos.
- `gestion_bd.py`: módulo para registrar y consultar información.
- `explorador_bd.py`: interfaz para explorar tablas y ejecutar SQL.
- `modelo_relacional.py`: presentación del modelo relacional y su estructura.
- `crear_tablas.py`: script para crear las tablas de la base de datos.
- `poblar_relaciones.py`: script para insertar datos de ejemplo relacionados.
- `verificar_bd.py`: utilidad para revisar tablas, vistas e índices.
- `edcee.db`: base de datos SQLite persistente.

## Tecnologías utilizadas

- Python
- Streamlit
- pandas
- plotly
- SQLite

## Requisitos

Asegúrate de tener instalado:
- Python 3.9 o superior
- pip

## Instalación

Instala las dependencias necesarias con:

```bash
pip install streamlit pandas plotly
```

## Ejecución

Desde la raíz del proyecto, ejecuta:

```bash
streamlit run centro_control.py
```

Si estás en Windows y usas un entorno virtual, puedes activarlo con:

```powershell
.venv\Scripts\Activate.ps1
```

## Base de datos

El proyecto usa SQLite como motor de base de datos local. La base incluye:
- 10 tablas principales;
- índices para optimizar consultas;
- vistas SQL para reportes comunes;
- relaciones entre entidades para mantener consistencia de datos.

## Arquitectura del sistema

El flujo general del proyecto es el siguiente:

```text
Usuario -> Streamlit UI -> Consultas SQL / CRUD -> SQLite DB
                 |                                 |
                 |                                 +-> Dashboards y reportes
                 +-> Módulos de gestión, exploración y modelado
```

## Flujo de uso recomendado

1. Crear la base de datos y tablas.
2. Poblar la base con datos de ejemplo.
3. Iniciar la aplicación con Streamlit.
4. Explorar los dashboards, gestionar datos y revisar el modelo relacional.

## Ejemplo rápido de uso

```bash
# 1. Activar entorno virtual
.venv\Scripts\Activate.ps1

# 2. Ejecutar la aplicación
streamlit run centro_control.py
```

## Contribución

Las contribuciones son bienvenidas. Si deseas mejorar el proyecto, puedes:
- proponer nuevas funcionalidades;
- corregir errores;
- mejorar la estructura de la base de datos;
- optimizar las consultas y visualizaciones.

## Autor

Proyecto desarrollado para el análisis y gestión de datos del sector eléctrico, con enfoque en visualización interactiva y modelado relacional.

## Licencia

Este proyecto se distribuye con fines académicos y de desarrollo. Puedes adaptarlo y ampliarlo según tus necesidades.

## Nota

Este proyecto está orientado a la gestión operativa, el análisis de datos y la exploración de información en un contexto de distribución y comercialización de energía eléctrica.
