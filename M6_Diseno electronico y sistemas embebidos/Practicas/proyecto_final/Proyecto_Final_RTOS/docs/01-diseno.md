# 01 — Diseño de la demostración (se completa ANTES de usar la IA)

> Rúbrica: «decisiones propias, justificadas y registradas antes de usar la IA». Haz commit de este archivo completo antes del primer prompt; la fecha del commit es la evidencia.

## 0. Decisiones previas

**0.1 Circuito base.** El enunciado pide partir del `hardware/diagram.json` del repositorio del curso (el «nodo de monitoreo» de las clases). Ese archivo no está en el vault.
- [ ] Copiarlo a `hardware/diagram.json` (reemplaza el marcador).
- Componentes del nodo: TODO (lista).

**0.2 Caso de aplicación.** Dos caminos; elegir uno y justificarlo:
- **A. Sobre el nodo del curso tal cual** (lo más seguro frente a la rúbrica).
- **B. Controlador de semáforo de tres fases con botón peatonal**, que conecta con SynchroCity (el enunciado, sección VIII, permite proponer un tema relacionado con la tesis «debidamente justificado»). Agrega LEDs y un botón al circuito: hay que justificarlo en el informe y, si el tutor no lo ha aprobado, conviene consultarle antes.

Decisión: TODO. Justificación: TODO.

## 1. Pregunta que la demostración debe responder

TODO — una frase. Ejemplo de forma (no de contenido): «¿Qué capa de verificación detecta cada tipo de defecto del firmware generado?».

## 2. Tabla de tareas

| Tarea | Función | Prioridad | Periodo / disparo | Pila (bytes) | Núcleo |
|---|---|---|---|---|---|
| TODO | | | | | |

## 3. Mecanismos de sincronización y recursos

| Recurso compartido | Quién lo usa | Mecanismo (cola, semáforo, mutex, notificación) | Por qué ese |
|---|---|---|---|
| TODO | | | |

## 4. Resultado esperado (se escribe antes de ejecutar nada)

| Magnitud | Cómo se mide en Wokwi | Valor esperado |
|---|---|---|
| TODO | | |

## 5. Defectos que se espera encontrar (hipótesis)

Antes de generar código, anota qué errores crees que cometerá la IA con esta especificación. Al final se compara con lo que realmente apareció (`03-verificacion.md`, catálogo). Una hipótesis que falla también es un resultado.

1. TODO

## 6. Criterios de aceptación

El firmware se acepta solo si: compila sin advertencias, cumple los criterios de `03-verificacion.md` y reproduce el resultado esperado de la sección 4.
