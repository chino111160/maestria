# Problema 12.2-6: Análisis de Convexidad y Concavidad

## 📁 Archivos en esta carpeta

### 📄 Documentos de Referencia
- **SOLUCION_COMPLETA.md** ← **EMPIEZA AQUÍ** 🎯
  - Resumen de resultados en tabla
  - Explicación detallada de cada función
  - Cómo interpretar los gráficos

- **TUTORIAL.md**
  - Guía paso a paso para principiantes
  - Conceptos teóricos explicados
  - Cómo usar Julia

### 🔧 Scripts de Julia
- **solucion.jl**
  - Calcula derivadas simbólicamente
  - Clasifica cada función
  - Ejecuta: `julia solucion.jl`

- **graficos.jl**
  - Genera gráficos visuales
  - Crea carpeta `graficos/` con 5 imágenes PNG
  - Ejecuta: `julia graficos.jl`

- **instalar_paquetes.jl**
  - Instala dependencias necesarias
  - Ejecuta una sola vez: `julia instalar_paquetes.jl`

### 📊 Gráficos Generados
La carpeta `graficos/` contiene:
- `a_funcion.png` - Función: 10x - x²
- `b_funcion.png` - Función: x³ + 6x² + 12x
- `c_funcion.png` - Función: 2x³ - 3x²
- `d_funcion.png` - Función: x⁴ + x²
- `e_funcion.png` - Función: x³ + x⁴

Cada gráfico tiene 3 paneles:
1. **Azul (arriba)** - Función original f(x)
2. **Verde (centro)** - Primera derivada f'(x)
3. **Rojo (abajo)** - Segunda derivada f''(x) ← **IMPORTANTE**

---

## 🚀 Pasos para Empezar

### Opción 1: Solo leer la solución
```
Abre: SOLUCION_COMPLETA.md
```

### Opción 2: Ejecutar todo
```powershell
# 1. Instalar dependencias (solo la primera vez)
julia instalar_paquetes.jl

# 2. Ver análisis algebraico
julia solucion.jl

# 3. Generar gráficos
julia graficos.jl

# 4. Abre la carpeta graficos/ y visualiza los PNG
```

### Opción 3: Aprender paso a paso
```
Abre: TUTORIAL.md
```

---

## 📋 Respuestas Rápidas

| Función | Tipo |
|---------|------|
| a) 10x - x² | **CÓNCAVA** ∩ |
| b) x³ + 6x² + 12x | **NINGUNA** |
| c) 2x³ - 3x² | **NINGUNA** |
| d) x⁴ + x² | **CONVEXA** 🌙 |
| e) x³ + x⁴ | **NINGUNA** |

---

## 💡 Pro Tips

1. **El gráfico rojo es la clave** → Observa si está arriba o abajo de y=0
2. **Si f''(x) es constante** → Siempre convexa O siempre cóncava
3. **Si f''(x) es lineal o polinomio** → Probablemente tiene punto de inflexión
4. **Los números dicen la verdad** → Confía en la matemática, no solo en lo visual

---

## ❓ ¿Cómo puedo modificar esto?

- **Cambiar rango de gráficos**: Edita `graficos.jl`, línea con `rango`
- **Analizar nuevas funciones**: Añade a `solucion.jl` y `graficos.jl` en el diccionario `funciones`
- **Cambiar colores**: Modifica `color=:blue`, `color=:green`, `color=:red` en `graficos.jl`

---

¡Ahora tienes todo para entender y resolver este problema! 🎉
