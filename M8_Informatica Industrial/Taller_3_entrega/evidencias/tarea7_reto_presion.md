# Taller 3 · Práctica 2 · Tarea 7 — Reto: mi propia variable (`PLC1.Presion`) y el método `Reiniciar()`

Hecho el 14-oct-2026 con la pestaña «Editor» del Explorador OPC UA (`localhost:8600`), y comprobado contra
`opcua-py` (`opc.tcp://172.28.0.21:4840/lab/`).

## 1. Qué se pidió y cómo se configuró

| Elemento | Valor puesto en el Editor |
|---|---|
| Objeto | `PLC1` (ns=2;s=PLC1) |
| Variable | `Presion`, tipo Double, valor inicial 0, **solo lectura** (casilla «los clientes pueden escribirla» sin marcar) |
| Unidad | `bar` (propiedad EngineeringUnits) |
| Simulación | senoide, centro 1, amplitud 0,5, periodo 30 s → oscila entre 0,5 y 1,5 bar |
| Rango (EURange) | 0 … 2 |
| Método | `Reiniciar()` activado en PLC1 (casilla «Método» del objeto) |
| Aplicado con | «Guardar y reiniciar opcua-py» (el Explorador respondió «opcua-py reiniciado con el modelo nuevo», 1,5 s) |

El guion de la guía no indicaba si `Presion` debía ser escribible; se dejó de solo lectura, como un
sensor.

## 2. Líneas nuevas de `opcua/server.py` (las marcadas en verde en el editor)

Las que añade este reto (líneas 40–46 y 55 del archivo generado):

```python
40    plc1_presion = await plc1.add_variable(f"ns={ns};s=PLC1.Presion", f"{ns}:Presion", 0.0, ua.VariantType.Double)   # bar
41    await plc1_presion.add_property(f"ns={ns};s=PLC1.Presion.EngineeringUnits", "EngineeringUnits", 'bar')   # unidad visible en UaExpert/Ignition
42    await plc1_presion.add_property(f"ns={ns};s=PLC1.Presion.EURange", "EURange", ua.Range(Low=0, High=2))   # rango de ingeniería
43    async def plc1_reiniciar(parent):   # método Reiniciar: devuelve las variables escribibles a su valor inicial
44        await plc1_led.write_value(ua.Variant(False, ua.VariantType.Boolean))
45        return [ua.Variant(1, ua.VariantType.Int32)]   # cuántas se reiniciaron
46    await plc1.add_method(f"ns={ns};s=PLC1.Reiniciar", f"{ns}:Reiniciar", plc1_reiniciar, [], [ua.VariantType.Int32])
...
55            await plc1_presion.write_value(1 + 0.5 * math.sin(2 * math.pi * t / 30))   # senoide
```

El método devuelve un `Int32` con el número de variables escribibles reiniciadas: 1, porque la única
escribible de PLC1 es `LED`.

El Editor marcó además otras líneas nuevas que no son de este reto (18, 25–29, 36–37 y el comentario de la 51:
`set_application_uri` y las propiedades EngineeringUnits/EURange de Nivel, Temperatura y `PLC1.Temperatura`).
Ya estaban pendientes de guardar en el modelo que trajo el `git pull` del profesor; al guardar se escribieron
junto con las nuestras.

## 3. Comprobación

Lectura directa del servidor con un cliente `asyncua` (contenedor temporal en la red `ot-lab`):

```
Variable 2:Presion = 0.896... | EngineeringUnits=bar | EURange=0.0..2.0
Method   2:Reiniciar
```

En el dibujo del Explorador, `PLC1.Presion` aparece como «senoide 1 ± 0.5 bar · 30 s», con valores en vivo
(1,37 bar en una lectura) y el método `Reiniciar()` con su botón «llamar».

## 4. Llamada al método (CallResponse)

Para ver un efecto, primero se puso `PLC1.LED` en ON desde el botón «conmutar» (WriteRequest 93 B, respuesta
Good) y después se pulsó «llamar» en `Reiniciar()`:

| Mensaje | Resumen | Bytes |
|---|---|---|
| CallRequest | `get_node('ns=2;s=PLC1').call_method('ns=2;s=PLC1.Reiniciar')` | 99 B |
| CallResponse | **Good** · «reiniciadas 1» · 32,4 ms | 81 B |

Resultado: el LED pasó de **ON a OFF**.

## 5. Pendiente (lo debe hacer el estudiante en su equipo)

- **UaExpert:** leer `PLC1.Presion` y mostrar en Attributes/Properties la propiedad **EngineeringUnits** (`bar`)
  y **EURange** (0–2) — captura de pantalla.
- **Ignition (Quick Client):** leer `PLC1.Presion` suscrita. Requiere iniciar sesión en el Gateway.
- La guía pide una captura de UaExpert con EngineeringUnits y el CallResponse; el CallResponse está arriba.
- **Avance del bloque 4** (opcional): conectar a `opc-plc` con Basic256Sha256 · SignAndEncrypt y comparar la pestaña
  Mensajes.

## 6. Efectos en el repositorio del laboratorio

«Guardar» reescribió `~/ot-lab/opcua/modelo.json` y `~/ot-lab/opcua/server.py` (modificados, sin confirmar en git),
y «reiniciar» recreó el contenedor `opcua-py`: lo escrito en sus variables volvió a los valores iniciales.
`modelo.json` también se normalizó al formato actual del editor (bloque `seguridad`, `rango` en Nivel y
Temperatura, `metodo_reset`). Para volver al modelo del profesor: `git checkout -- opcua/` en `~/ot-lab` y después
`docker compose restart opcua-py` (el contenedor tiene `./opcua` montado en `/app`, según la guía).
