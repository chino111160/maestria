---
tipo: concepto
modulo: [M5]
tags: [grafos, percolacion, robustez-de-redes, componente-gigante, redes-libres-de-escala]
fecha_creacion: 2026-09-16
fecha_actualizacion: 2026-09-16
fuentes: 1
estado: activo
---

# Teoría de percolación: componente gigante y robustez de redes

Unidad 4 del módulo [[../modulos/m5-redes-complejas|M5]]. Responde: ¿cuánta fracción de una red se puede perder antes de que deje de estar globalmente conectada? Es el núcleo común de las cascadas eléctricas y las epidemias en redes.

## Componente gigante como parámetro de orden

**Percolación de sitios**: cada nodo presente con probabilidad `p` (modela fallo/ataque de nodos). **Percolación de enlaces**: cada arista presente con probabilidad `p` (modela fallo de enlaces y propagación de epidemias).

`P∞(p)` = fracción de nodos en el **componente gigante** (GCC, mayor conjunto de nodos mutuamente alcanzables — calculado con [[busqueda-en-grafos-bfs-dfs|BFS/DFS]]). `P∞=0` bajo el umbral, `P∞>0` sobre el umbral.

**Umbral de percolación `pc`**: transición de fase — un cambio infinitesimal de `p` produce un cambio macroscópico y abrupto en la conectividad (análogo a que el agua hierva). En un grafo aleatorio Erdős–Rényi, el componente gigante emerge cuando el grado medio `⟨k⟩=1`.

## Criterio de Molloy–Reed

```
κ = ⟨k²⟩ / ⟨k⟩ > 2  ⟺  existe componente gigante
```

Intuición: un nodo alcanzado por una arista debe tener, en promedio, más de un enlace adicional para propagar la conexión — el balance ocurre en `κ=2`. El segundo momento `⟨k²⟩` pondera fuertemente los hubs.

**Fracción crítica de remoción** (Cohen et al., 2000): `fc = 1 − 1/(κ₀−1)`. En redes libres de escala (exponente `2<γ<3`), `⟨k²⟩→∞` ⟹ `κ₀→∞` ⟹ `fc→1`: resisten casi cualquier fallo **aleatorio**.

## La paradoja robusto-frágil

Albert, Jeong & Barabási (2000), *"Error and attack tolerance of complex networks"* (Nature): Internet y la WWW son libres de escala — **tolerantes a fallos aleatorios, vulnerables a ataques dirigidos**.

- **Fallo aleatorio**: el azar rara vez golpea a los hubs; el GCC decae lentamente (ejemplo del deck: 6 de 12 nodos removidos al azar → GCC sigue en 50%).
- **Ataque dirigido** (remover nodos de mayor grado primero): reduce `⟨k²⟩` bruscamente. En el mismo ejemplo, remover solo los 2 hubs (17% de los nodos) colapsa el GCC a 17%.

Implicación de diseño: proteger unos pocos hubs mejora enormemente la resiliencia ante ataques intencionados; la red que resiste perder la mitad de sus nodos al azar puede colapsar al perder los 2 nodos "correctos".

## Cómo se mide (algoritmo)

1. Remover una fracción `f` de nodos (aleatoria o dirigida).
2. Recorrer con BFS desde cada nodo no visitado → marcar componentes.
3. GCC = mayor componente / N = `P∞(1-f)`.
4. Repetir para `f=0...1` → curva de robustez.

Costo por punto: `O(V+E)` (un BFS completo). En la práctica se promedia sobre múltiples realizaciones aleatorias.

## Relación con otros temas de M5

- BFS/DFS miden el tamaño del componente gigante en cada paso de remoción.
- El **corte mínimo** de [[flujo-maximo-ford-fulkerson-edmonds-karp]] es la versión "dirigida" (s-t) de la misma pregunta de fragilidad estructural: optimización pregunta "¿cuánto flujo cabe?", robustez pregunta "¿cuánto daño soporta la red?".
- Sirve de base teórica a cascadas de fallos en redes eléctricas y a modelos de epidemias en redes (ambos: percolación con dinámica temporal encima).

## Aplicaciones

Resiliencia de Internet (routers/sistemas autónomos), infraestructura crítica (energía/agua/transporte — conjunto mínimo de nodos cuya caída desconecta el servicio), inmunización epidemiológica (inmunizar hubs eleva el umbral de brote), alcance máximo de cascadas de desinformación en redes sociales.

## Fuentes

- `M5 Redes Complejas/teoria/Teoría de Percolación — Redes Complejas — Universidad de Cuenca.html`

## Ver también

[[busqueda-en-grafos-bfs-dfs]], [[flujo-maximo-ford-fulkerson-edmonds-karp]], [[../entidades/proyecto-percolacion-sombra-digital]]
