# Informe de análisis de la red social

## Resumen de la red
- Número de nodos: 4038
- Número de aristas: 87887
- Densidad: 0.010783
- Grado medio: 43.5300
- Componentes conectados: 19
- Tamaño de la componente gigante: 4015

## Visualización
La siguiente visualización muestra la estructura global sin etiquetas de nodo, permitiendo apreciar la densidad de conexiones.

![Estructura de la Red Social](red_social.svg)

## Top 10 nodos por centralidad
### Centralidad de grado
- Nodo 107: 0.258608
- Nodo 1684: 0.196185
- Nodo 1912: 0.187020
- Nodo 3437: 0.135497
- Nodo 2543: 0.072826
- Nodo 2347: 0.072083
- Nodo 1888: 0.062918
- Nodo 1800: 0.060689
- Nodo 1663: 0.058212
- Nodo 1352: 0.057964

### Centralidad de intermediación
- Nodo 107: 0.436525
- Nodo 1684: 0.339118
- Nodo 1912: 0.234731
- Nodo 3437: 0.234467
- Nodo 1085: 0.140256
- Nodo 698: 0.114829
- Nodo 567: 0.100820
- Nodo 171: 0.080057
- Nodo 119: 0.076551
- Nodo 58: 0.069872

### Centralidad de cercanía
- Nodo 107: 0.418401
- Nodo 1684: 0.373003
- Nodo 428: 0.369720
- Nodo 563: 0.368900
- Nodo 58: 0.366529
- Nodo 171: 0.350992
- Nodo 348: 0.345942
- Nodo 414: 0.345612
- Nodo 1171: 0.344538
- Nodo 483: 0.343412

## Detección de Comunidades
- **Algoritmo utilizado:** Detección de comunidades (Label Propagation / Louvain proxy)
- **Número de comunidades detectadas:** 58
- **Modularidad:** 0.8134
*(Nota: Una modularidad superior a 0.3 indica que las comunidades detectadas tienen conexiones fuertes internamente y pocas conexiones con otros grupos, lo cual refleja una clara estructura de grupos o "burbujas sociales" dentro de esta red de Facebook).*

## Conclusiones
- La red presenta una alta modularidad, confirmando la existencia de grupos sociales muy bien definidos (posiblemente círculos de amigos, familias o grupos de la universidad).
- La red es grande y está dominada por una componente gigante, lo que indica una estructura social altamente cercana.
- Los nodos con mayor grado actúan como hubs locales con muchas conexiones directas.
- Los nodos con mayor intermediación suelen ser puentes importantes entre comunidades o subgrupos.
- Los nodos con mayor cercanía son aquellos mejor posicionados para difundir información rápidamente dentro de la red.
- La comparación de las métricas muestra que los hubs no siempre coinciden con los puentes, lo que sugiere una división entre popularidad y rol de conexión estratégica.
