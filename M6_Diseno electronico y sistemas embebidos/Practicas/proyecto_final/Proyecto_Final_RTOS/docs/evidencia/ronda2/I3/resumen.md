# I3 — T_panel imprime sin tomar el mutex de la consola: capa 5

- 2026-11-26, 14:45. Huella ELF comprobada en el arranque: `323ad688f`. Log: `serial-20261126-144550.log` (60 s, corriente alta para que el panel tenga 5 líneas, pulsaciones seguidas).
- Resultado: **la simulación NO lo detecta.** 60 paneles, **0 mezclados**, 9 alarmas reconocidas (19 µs), ninguna línea rota. `capturar_serie.py`: PASA.
- Por qué: para mezclar un panel, una «Alarma reconocida» tiene que caer justo en los pocos milisegundos en que T_panel está escribiendo (≈ 200 caracteres a 115 200 baudios, ≈ 17 ms por segundo, menos del 2 % del tiempo). Con 9 pulsaciones la probabilidad de verlo es de alrededor de un 15 %. Es una condición de carrera clásica: el defecto existe siempre, pero solo se manifiesta de vez en cuando.
- Nota sobre el log: la columna de ms es la hora del PC al recibir las líneas, que llegan en bloques de ≈ 1 s; no sirve para medir la separación entre una alarma y un panel.
- Conclusión: lo detecta la **revisión manual** (T_panel llama a `printf` sin `consola_tomar()`), no la simulación en un tiempo razonable.
