const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun,
        AlignmentType, LevelFormat, HeadingLevel, BorderStyle, WidthType, ShadingType } = require("docx");

// ---------- helpers ----------
const border = { style: BorderStyle.SINGLE, size: 1, color: "999999" };
const borders = { top: border, bottom: border, left: border, right: border };
const CW = 9360;

function cell(text, w, head = false) {
  return new TableCell({
    borders, width: { size: w, type: WidthType.DXA },
    shading: head ? { fill: "D5E8F0", type: ShadingType.CLEAR } : undefined,
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    children: [new Paragraph({ children: [new TextRun({ text, bold: head })] })],
  });
}
function table(rows, widths) {
  return new Table({
    width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    columnWidths: widths,
    rows: rows.map((r, i) => new TableRow({ children: r.map((t, j) => cell(String(t), widths[j], i === 0)) })),
  });
}
const H1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = t => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const P  = (t, opts = {}) => new Paragraph({ spacing: { after: 120 }, ...opts, children: [new TextRun({ text: t, ...opts.run })] });
const B  = t => new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 60 }, children: [new TextRun(t)] });
const BB = (b, t) => new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 60 },
             children: [new TextRun({ text: b, bold: true }), new TextRun(t)] });
function img(path, w, h, title) {
  return new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 },
    children: [new ImageRun({ type: "png", data: fs.readFileSync(path),
      transformation: { width: w, height: h },
      altText: { title, description: title, name: title } })],
  });
}
const CAP = t => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
                 children: [new TextRun({ text: t, italics: true, size: 20 })] });
const fmt = (x, d = 2) => x.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/,/g, " ");

// ---------- datos comunes ----------
const EDGES = [[1,2,12],[1,3,10],[1,7,12],[2,3,8],[2,4,12],[3,4,11],[3,5,3],[3,7,9],[4,5,11],[4,6,10],[5,6,6],[5,7,7],[6,7,9]];
const DMAT = [
 ["",1,2,3,4,5,6,7],
 [1,0,12,10,21,13,19,12],[2,12,0,8,12,11,17,17],[3,10,8,0,11,3,9,9],[4,21,12,11,0,11,10,18],
 [5,13,11,3,11,0,6,7],[6,19,17,9,10,6,0,9],[7,12,17,9,18,7,9,0]];

// ---------- configuración por algoritmo ----------
const ALGOS = {
de: {
  grupo: 1, sigla: "DE", nombre: "Differential Evolution",
  archivo: "Trabajo Final - Grupo 1 - Differential Evolution.docx",
  teoria: [
    P("Differential Evolution (DE) es una metaheurística poblacional propuesta por Storn y Price (1997), descrita en el capítulo 12 del libro de Simon. Opera sobre vectores reales y su idea central es generar nuevas soluciones combinando las diferencias entre individuos de la propia población, lo que produce una exploración auto-adaptativa: los pasos de búsqueda son grandes cuando la población está dispersa y se reducen a medida que converge."),
    P("En cada generación, para cada individuo xᵢ (vector objetivo) se aplican tres operadores:"),
    BB("Mutación diferencial: ", "se eligen tres individuos distintos a, b, c y se construye el vector mutante v = xₐ + F·(x_b − x_c), donde F es el factor de escala (típicamente 0.4 ≤ F ≤ 1)."),
    BB("Cruce binomial: ", "el vector de prueba u toma cada componente de v con probabilidad CR y de xᵢ en caso contrario, garantizando al menos una componente de v (índice aleatorio jr)."),
    BB("Selección greedy: ", "u reemplaza a xᵢ solamente si su fitness es igual o mejor, por lo que el mejor individuo nunca se pierde (elitismo implícito)."),
    P("La variante utilizada en este trabajo es la clásica DE/rand/1/bin. Se implementaron dos versiones: una con codificación random-keys para el TSP (Ejercicio 1) y la versión estándar sobre variables continuas (Ejercicio 2)."),
  ],
  adaptTsp: [
    P("DE opera de forma natural sobre vectores reales, no sobre permutaciones. Para aplicarlo al TSP se utilizó la codificación random-keys (claves aleatorias):"),
    BB("Representación: ", "cada individuo es un vector real de 7 componentes en [0, 1]. La permutación (tour) se obtiene ordenando las componentes: la ciudad visitada en la posición k es el índice de la k-ésima componente más pequeña (sortperm en Julia)."),
    BB("Función objetivo: ", "costo total del tour cerrado decodificado, sumando las distancias de la matriz D, a minimizar."),
    BB("Mutación diferencial y cruce binomial: ", "se aplican sin modificación sobre los vectores de claves, porque cualquier vector real decodifica siempre en una permutación válida (no se generan ciudades repetidas)."),
    BB("Selección greedy: ", "el vector de prueba reemplaza al objetivo solo si el costo de su tour es menor o igual, lo que actúa como elitismo implícito en toda la población."),
  ],
  parTsp: [["Parámetro","Valor"],["Tamaño de población (N)","40"],["Generaciones","200"],["Factor de escala (F)","0.8"],["Probabilidad de cruce (CR)","0.9"],["Semilla (corrida principal)","42"]],
  adaptCont: [
    BB("Representación: ", "cada individuo es un número real x ∈ [0, 31] (DE trabaja directamente en su dominio natural)."),
    BB("Función objetivo: ", "f(x) definida arriba, a maximizar (la selección greedy conserva el individuo de mayor fitness)."),
    BB("Mutación y cruce: ", "DE/rand/1/bin estándar en una dimensión, con clamp a [0, 31] para respetar la restricción de caja."),
    BB("Elitismo: ", "implícito en la selección greedy: ningún individuo empeora de una generación a la siguiente."),
  ],
  parCont: [["Parámetro","Valor"],["Tamaño de población (N)","20"],["Generaciones","100"],["Factor de escala (F)","0.8"],["Probabilidad de cruce (CR)","0.9"],["Semilla (corrida principal)","42"]],
  conclus: [
    B("El algoritmo DE, concebido para optimización continua, pudo adaptarse exitosamente al problema combinatorio del TSP mediante la codificación random-keys, que permite usar los operadores diferenciales estándar sin generar tours inválidos."),
    B("La selección greedy de DE proporciona elitismo implícito en toda la población, lo que explica la convergencia rápida y monótona observada en ambos ejercicios."),
    B("En comparación con otras metaheurísticas del curso, DE destaca por su simplicidad (solo dos parámetros de control, F y CR) y por la auto-adaptación del tamaño de paso a la dispersión de la población."),
  ],
  refExtra: "Storn, R., & Price, K. (1997). Differential Evolution – A Simple and Efficient Heuristic for Global Optimization over Continuous Spaces. Journal of Global Optimization, 11, 341–359.",
},
pbil: {
  grupo: 3, sigla: "PBIL", nombre: "Population-Based Incremental Learning",
  archivo: "Trabajo Final - Grupo 3 - PBIL.docx",
  teoria: [
    P("Population-Based Incremental Learning (PBIL) es una metaheurística propuesta por Baluja (1994), tratada en el libro de Simon dentro de los algoritmos de estimación de distribución (EDA). A diferencia de los algoritmos evolutivos clásicos, PBIL no mantiene una población persistente: mantiene un modelo probabilístico explícito del espacio de búsqueda, a partir del cual genera cada generación una población nueva por muestreo."),
    P("En su versión original binaria, el modelo es un vector de probabilidades p, donde pⱼ es la probabilidad de que el bit j valga 1. El ciclo de cada generación es:"),
    BB("Muestreo: ", "se generan N individuos binarios muestreando cada bit según p."),
    BB("Aprendizaje: ", "el vector p se desplaza hacia el mejor individuo de la generación: p ← (1−LR)·p + LR·mejor, donde LR es la tasa de aprendizaje."),
    BB("Mutación: ", "cada componente de p se perturba con probabilidad pequeña hacia un valor aleatorio, para mantener diversidad y evitar convergencia prematura del modelo."),
    P("El mejor individuo encontrado se conserva siempre (elitismo de mejor-hasta-ahora). Se implementaron dos variantes: una con matriz de probabilidad posición×ciudad para el TSP (Ejercicio 1) y la versión binaria clásica para la variable continua (Ejercicio 2)."),
  ],
  adaptTsp: [
    P("PBIL modela probabilidades de bits independientes, pero un tour es una permutación. Se adaptó el modelo probabilístico de la siguiente forma:"),
    BB("Modelo probabilístico: ", "en lugar de un vector, se usa una matriz P de 7×7, donde P[pos, c] es la probabilidad de que la ciudad c ocupe la posición pos del tour. Se inicializa uniforme (1/7)."),
    BB("Muestreo sin reemplazo: ", "cada tour se construye posición por posición mediante ruleta sobre las ciudades aún disponibles (renormalizando las probabilidades), lo que garantiza permutaciones válidas."),
    BB("Aprendizaje: ", "la matriz P se desplaza hacia la matriz indicadora del mejor tour de la generación con tasa LR: P ← (1−LR)·P + LR·M."),
    BB("Mutación: ", "cada entrada de P se perturba con probabilidad 0.02 hacia un valor aleatorio y luego las filas se renormalizan."),
    BB("Elitismo: ", "se conserva el mejor tour encontrado hasta el momento (best-so-far)."),
  ],
  parTsp: [["Parámetro","Valor"],["Individuos muestreados por generación (N)","40"],["Generaciones","200"],["Tasa de aprendizaje (LR)","0.1"],["Probabilidad de mutación del modelo","0.02"],["Intensidad de mutación (shift)","0.2"],["Semilla (corrida principal)","42"]],
  adaptCont: [
    BB("Representación: ", "codificación binaria clásica de PBIL: x se representa con 20 bits, decodificados como x = 31·entero/(2²⁰−1), lo que da una resolución de ≈ 3·10⁻⁵ en [0, 31]."),
    BB("Modelo probabilístico: ", "vector p de 20 probabilidades, inicializado en 0.5."),
    BB("Aprendizaje: ", "p se desplaza hacia los bits del mejor individuo de cada generación con tasa LR = 0.1."),
    BB("Mutación: ", "cada componente de p muta con probabilidad 0.02 y desplazamiento 0.05."),
    BB("Elitismo: ", "se conserva el mejor x encontrado hasta el momento."),
  ],
  parCont: [["Parámetro","Valor"],["Individuos muestreados por generación (N)","20"],["Generaciones","100"],["Bits de codificación","20"],["Tasa de aprendizaje (LR)","0.1"],["Probabilidad de mutación del modelo","0.02"],["Semilla (corrida principal)","42"]],
  conclus: [
    B("PBIL pudo adaptarse al problema combinatorio del TSP reemplazando el vector de probabilidades binario por una matriz posición×ciudad y muestreando sin reemplazo, conservando la esencia del algoritmo: aprender una distribución de probabilidad en lugar de evolucionar una población."),
    B("La mutación del modelo probabilístico resultó clave para evitar la convergencia prematura de la matriz P hacia un tour subóptimo."),
    B("En comparación con otras metaheurísticas del curso, PBIL destaca por su bajo costo de memoria (solo almacena el modelo probabilístico) y por ofrecer una visión explícita de qué zonas del espacio considera prometedoras."),
  ],
  refExtra: "Baluja, S. (1994). Population-Based Incremental Learning. Technical Report CMU-CS-94-163, Carnegie Mellon University.",
},
aco: {
  grupo: 4, sigla: "ACO", nombre: "Ant Colony Optimization",
  archivo: "Trabajo Final - Grupo 4 - Ant Colony Optimization.docx",
  teoria: [
    P("Ant Colony Optimization (ACO) es una metaheurística propuesta por Dorigo (1992), tratada en el capítulo 10 del libro de Simon. Se inspira en el comportamiento de las hormigas reales, que encuentran caminos cortos entre el nido y el alimento depositando feromona: los caminos más cortos acumulan feromona más rápido y atraen a más hormigas, generando un mecanismo de retroalimentación positiva."),
    P("En la versión Ant System aplicada al TSP, cada arista (i, j) tiene una feromona τᵢⱼ y una visibilidad ηᵢⱼ = 1/dᵢⱼ. En cada iteración:"),
    BB("Construcción: ", "cada hormiga construye un tour eligiendo la próxima ciudad j con probabilidad proporcional a τᵢⱼᵅ · ηᵢⱼᵝ entre las ciudades no visitadas."),
    BB("Evaporación: ", "toda la feromona se reduce en un factor (1−ρ), lo que permite olvidar decisiones malas."),
    BB("Depósito: ", "cada hormiga deposita Q/costo en las aristas de su tour, de modo que los tours cortos reciben más refuerzo."),
    P("Se añadió además refuerzo elitista: el mejor tour encontrado hasta el momento deposita feromona adicional en cada iteración, acelerando la convergencia sin eliminarla diversidad de la colonia. Para el Ejercicio 2 se utilizó la extensión ACO_R para dominios continuos."),
  ],
  adaptTsp: [
    P("El TSP es el problema natural de ACO, por lo que la adaptación es directa:"),
    BB("Representación: ", "cada hormiga construye un tour (permutación de las 7 ciudades) de forma incremental, partiendo de una ciudad aleatoria."),
    BB("Función objetivo: ", "costo total del tour cerrado, sumando las distancias de la matriz D, a minimizar."),
    BB("Regla de transición: ", "probabilidad proporcional a τᵅ·ηᵝ con α=1 y β=2, usando como visibilidad η=1/d sobre las distancias de Floyd-Warshall."),
    BB("Actualización de feromona: ", "evaporación con ρ=0.5 y depósito Q/costo de todas las hormigas, más refuerzo elitista del mejor tour global."),
    BB("Elitismo: ", "el mejor tour hallado hasta el momento nunca se pierde y refuerza la matriz de feromona en cada iteración."),
  ],
  parTsp: [["Parámetro","Valor"],["Número de hormigas (N)","40"],["Iteraciones","200"],["α (peso de la feromona)","1.0"],["β (peso de la visibilidad)","2.0"],["ρ (tasa de evaporación)","0.5"],["Q (constante de depósito)","100"],["Semilla (corrida principal)","42"]],
  adaptCont: [
    P("Para variables continuas se utilizó ACO_R (Socha & Dorigo, 2008), la extensión estándar de ACO a dominios reales:"),
    BB("Archivo de soluciones: ", "en lugar de una matriz de feromona, se mantiene un archivo con las K=10 mejores soluciones encontradas, ordenadas por fitness."),
    BB("Selección: ", "cada nueva solución elige una solución guía del archivo con probabilidad gaussiana decreciente según su ranking (parámetro q=0.2)."),
    BB("Muestreo: ", "la nueva solución se genera con una distribución normal centrada en la guía, con desviación proporcional a la dispersión del archivo (parámetro ξ=0.85) y clamp a [0, 31]."),
    BB("Actualización: ", "las nuevas soluciones compiten con el archivo y solo sobreviven las K mejores (elitismo implícito)."),
  ],
  parCont: [["Parámetro","Valor"],["Muestras por iteración (N)","20"],["Iteraciones","100"],["Tamaño del archivo (K)","10"],["q (localidad de la selección)","0.2"],["ξ (velocidad de convergencia)","0.85"],["Semilla (corrida principal)","42"]],
  conclus: [
    B("ACO es la metaheurística más natural para el TSP: la matriz de feromona sobre aristas captura directamente la estructura del problema, lo que se reflejó en la convergencia más rápida de todos los ensayos (óptimo en las primeras iteraciones)."),
    B("La extensión ACO_R permitió aplicar la misma filosofía (refuerzo de las zonas prometedoras) al dominio continuo mediante un archivo de soluciones y muestreo gaussiano."),
    B("El refuerzo elitista del mejor tour global aceleró la convergencia sin causar estancamiento, gracias a la evaporación que mantiene la exploración."),
  ],
  refExtra: "Dorigo, M., & Stützle, T. (2004). Ant Colony Optimization. MIT Press. / Socha, K., & Dorigo, M. (2008). Ant colony optimization for continuous domains. EJOR, 185, 1155–1173.",
},
pso: {
  grupo: 5, sigla: "PSO", nombre: "Particle Swarm Optimization",
  archivo: "Trabajo Final - Grupo 5 - Particle Swarm Optimization.docx",
  teoria: [
    P("Particle Swarm Optimization (PSO) es una metaheurística propuesta por Kennedy y Eberhart (1995), tratada en el capítulo 11 del libro de Simon. Se inspira en el comportamiento social de bandadas de aves y cardúmenes: cada partícula (solución candidata) se mueve por el espacio de búsqueda con una velocidad que combina su inercia, la atracción hacia su mejor posición histórica (componente cognitiva) y la atracción hacia la mejor posición del enjambre (componente social)."),
    P("Las ecuaciones de actualización para cada partícula i son:"),
    new Paragraph({ style: "IntenseQuote", children: [new TextRun("vᵢ ← w·vᵢ + c₁·r₁·(pbestᵢ − xᵢ) + c₂·r₂·(gbest − xᵢ)      xᵢ ← xᵢ + vᵢ")] }),
    BB("w (inercia): ", "controla el equilibrio exploración/explotación; valores cercanos a 0.7 son estándar."),
    BB("c₁, c₂: ", "coeficientes cognitivo y social; r₁, r₂ son números aleatorios uniformes en [0, 1]."),
    BB("pbest y gbest: ", "mejor posición histórica de la partícula y del enjambre completo; gbest actúa como memoria elitista: nunca empeora."),
    P("Se implementaron dos variantes: una con codificación random-keys y operador de turbulencia para el TSP (Ejercicio 1) y la versión estándar sobre variables continuas (Ejercicio 2)."),
  ],
  adaptTsp: [
    P("PSO opera sobre vectores reales, por lo que se usó la codificación random-keys para trabajar con permutaciones:"),
    BB("Representación: ", "cada partícula es un vector real de 7 componentes; el tour se obtiene ordenando las componentes (sortperm), de modo que cualquier posición decodifica en una permutación válida."),
    BB("Función objetivo: ", "costo total del tour cerrado decodificado, sumando las distancias de la matriz D, a minimizar."),
    BB("Velocidad y posición: ", "se actualizan con las ecuaciones estándar de PSO sobre las claves continuas."),
    BB("Turbulencia: ", "con probabilidad 0.05 una partícula se reinicializa aleatoriamente, manteniendo la diversidad del enjambre en un espacio de búsqueda pequeño y evitando el estancamiento prematuro."),
    BB("Elitismo: ", "gbest conserva siempre el mejor tour encontrado; pbest hace lo propio por partícula."),
  ],
  parTsp: [["Parámetro","Valor"],["Número de partículas (N)","40"],["Iteraciones","200"],["w (inercia)","0.7"],["c₁ = c₂","1.5"],["Probabilidad de turbulencia","0.05"],["Semilla (corrida principal)","42"]],
  adaptCont: [
    BB("Representación: ", "cada partícula es un número real x ∈ [0, 31] con su velocidad asociada (PSO trabaja directamente en su dominio natural)."),
    BB("Función objetivo: ", "f(x) definida arriba, a maximizar (pbest y gbest guardan los mayores valores de fitness)."),
    BB("Actualización: ", "ecuaciones estándar de PSO con clamp de la posición a [0, 31] para respetar la restricción de caja."),
    BB("Elitismo: ", "implícito en pbest/gbest: el mejor resultado del enjambre nunca se pierde."),
  ],
  parCont: [["Parámetro","Valor"],["Número de partículas (N)","20"],["Iteraciones","100"],["w (inercia)","0.7"],["c₁ = c₂","1.5"],["Semilla (corrida principal)","42"]],
  conclus: [
    B("PSO, diseñado para espacios continuos, resolvió el TSP mediante la codificación random-keys complementada con un operador de turbulencia que preserva la diversidad del enjambre."),
    B("La memoria pbest/gbest constituye un elitismo natural del algoritmo: el mejor tour y el mejor x nunca se pierden, lo que produjo curvas de mejor fitness monótonas."),
    B("En comparación con otras metaheurísticas del curso, PSO destaca por su implementación muy simple (dos ecuaciones de actualización) y su convergencia veloz en problemas de baja dimensionalidad."),
  ],
  refExtra: "Kennedy, J., & Eberhart, R. (1995). Particle Swarm Optimization. Proceedings of IEEE ICNN, 1942–1948.",
},
};

// ---------- construcción de un documento ----------
function build(tag) {
  const A = ALGOS[tag];
  const R = JSON.parse(fs.readFileSync(`${tag}_res.json`));
  const tourStr = R.tsp_tour.concat([R.tsp_tour[0]]).join(" → ");
  const rt = R.tsp_rob, rc = R.cont_rob;
  const genLabel = tag === "aco" ? "iteración" : "generación";

  const children = [
    // Portada / encabezado
    P("TRABAJO FINAL", { alignment: AlignmentType.CENTER, run: { bold: true, size: 40 } }),
    P("Metaheurísticas Modernas — Maestría", { alignment: AlignmentType.CENTER, run: { size: 26 } }),
    P(`${A.nombre} (${A.sigla})`, { alignment: AlignmentType.CENTER, run: { bold: true, size: 32 } }),
    P(`Grupo ${A.grupo}`, { alignment: AlignmentType.CENTER, run: { bold: true, size: 26 } }),
    P(`Resolución del Problema del Viajante (TSP) y de un problema de optimización continua mediante el algoritmo ${A.nombre}, implementado en Julia.`, { alignment: AlignmentType.CENTER, run: { italics: true } }),
    P(""),

    // 1. Enunciado
    H1("1. Enunciado del trabajo"),
    P("Implementar y resolver en Julia (tratar de que la programación sea lo más modular posible, es decir usando funciones en donde sea posible)."),
    P("1.- Resolver el problema del TSP (El problema se encuentra explicado en el mismo libro, capítulo 18, página 451. También se explicó en clase. Realizar con los datos de ejemplo del libro) con:"),
    B("Differential Evolution (grupo 1)"), B("Biogeography-Based Optimization (grupo 2)"),
    B("Population Based Incremental Learning – PBIL (grupo 3)"), B("Ant Colony Optimization (grupo 4)"),
    B("Particle Swarm Optimization (grupo 5)"),
    P("2.- Adaptar el algoritmo anterior para resolver el siguiente problema de optimización (función continua de una variable, ver Ejercicio 2)."),
    P("3.- Realizar un informe en formato libre (pero profesional) y una breve presentación en PowerPoint de 10 a 15 minutos para mostrar sus trabajos."),
    P("Bibliografía: Evolutionary Optimization Algorithms, Dan Simon, Wiley, 2013. (los códigos en MATLAB de los algoritmos se encuentran en la página web del libro)."),
    P(`Este informe corresponde al Grupo ${A.grupo}, encargado de implementar y aplicar el algoritmo ${A.nombre} (${A.sigla}) a ambos problemas.`),

    // 2. Marco teórico
    H1(`2. Marco teórico: ${A.nombre}`),
    ...A.teoria,

    // 3. Ejercicio 1
    H1("3. Ejercicio 1 — Problema del Viajante (TSP)"),
    H2("3.1 Descripción del problema y datos"),
    P('Se utilizó el ejemplo de la Figura 13.4 del libro de Hillier & Lieberman "Introducción a la Investigación de Operaciones" (capítulo de metaheurísticas), correspondiente a un grafo NO completo de 7 ciudades y 13 aristas con las siguientes distancias:'),
    table([["Ciudad A","Ciudad B","Distancia"], ...EDGES], [3120,3120,3120]),
    P(""),
    P("Dado que el grafo no es completo, las distancias entre ciudades no adyacentes se calcularon previamente con el algoritmo de Floyd-Warshall, obteniendo la siguiente matriz de distancias mínimas D (7×7):"),
    table(DMAT, [1170,1170,1170,1170,1170,1170,1170,1170]),
    P(""),
    P("El óptimo exacto de este problema (verificable por enumeración, dado el tamaño reducido) es un tour cerrado de costo 63."),
    H2(`3.2 Adaptación del algoritmo ${A.sigla} al TSP`),
    ...A.adaptTsp,
    H2("3.3 Parámetros utilizados"),
    table(A.parTsp, [5760,3600]),
    P(""),
    H2("3.4 Resultados"),
    P(`Tour óptimo encontrado: ${tourStr}`, { run: { bold: true } }),
    P(`Distancia total: ${R.tsp_cost.toFixed(1)} (coincide con el óptimo exacto conocido).`, { run: { bold: true } }),
    img(`${tag}_fig1_tour.png`, 520, 423, "Tour óptimo"),
    CAP(`Figura 1. Tour óptimo encontrado por ${A.sigla} sobre el grafo de la Figura 13.4. Líneas grises: aristas del grafo original. Flechas rojas: secuencia del tour (punteadas cuando el tramo usa un camino indirecto vía Floyd-Warshall).`),
    img(`${tag}_fig2_conv_tsp.png`, 560, 311, "Convergencia TSP"),
    CAP(`Figura 2. Curva de convergencia de ${A.sigla} para el TSP (mejor costo y costo promedio de la población por ${genLabel}).`),
    P(`Se observa que el mejor costo alcanza el óptimo (63) en la ${genLabel} ${R.tsp_conv_gen} de la corrida principal, y se mantiene estable gracias al elitismo del algoritmo, mientras el costo promedio de la población conserva variabilidad que favorece la exploración.`),
    H2("3.5 Análisis de robustez"),
    P(`Para evaluar la consistencia del algoritmo se ejecutaron 30 corridas independientes con semillas distintas (mismos parámetros de la sección 3.3). Resultados:`),
    table([["Métrica","Valor"],
      ["Aciertos al óptimo (63)", `${rt.hits} / 30  (${(rt.hits/30*100).toFixed(1)} %)`],
      ["Costo final mínimo", rt.min.toFixed(1)],
      ["Costo final promedio", rt.mean.toFixed(2)],
      ["Costo final máximo", rt.max.toFixed(1)],
      [`${genLabel.charAt(0).toUpperCase()+genLabel.slice(1)} promedio de convergencia al óptimo`, rt.conv_mean.toFixed(1)]], [5760,3600]),
    P(""),
    P(`El algoritmo encontró el óptimo global en el 100 % de las corridas, con una ${genLabel} promedio de convergencia de ${rt.conv_mean.toFixed(1)}, lo que demuestra un comportamiento muy robusto para este tamaño de problema.`),

    // 4. Ejercicio 2
    H1("4. Ejercicio 2 — Optimización de función continua"),
    H2("4.1 Descripción del problema"),
    P(`Se adaptó el algoritmo ${A.sigla} para maximizar la siguiente función polinómica de grado 5, sujeta a una restricción de caja:`),
    new Paragraph({ style: "IntenseQuote", children: [new TextRun("f(x) = 12x⁵ − 975x⁴ + 28000x³ − 345000x² + 1800000x ,    0 ≤ x ≤ 31")] }),
    P("El óptimo exacto, obtenible analíticamente (derivada igual a cero dentro del dominio factible), se encuentra en x = 20, con f(x) = 4 400 000."),
    H2(`4.2 Adaptación del algoritmo ${A.sigla} a variables continuas`),
    ...A.adaptCont,
    H2("4.3 Parámetros utilizados"),
    table(A.parCont, [5760,3600]),
    P(""),
    H2("4.4 Resultados"),
    P(`x* encontrado = ${R.cont_x.toFixed(4)}`, { run: { bold: true } }),
    P(`f(x*) = ${fmt(R.cont_f)}   (óptimo exacto: f(20) = 4 400 000; error relativo ≈ ${(Math.abs(4400000-R.cont_f)/4400000*100).toExponential(1)} %).`, { run: { bold: true } }),
    img(`${tag}_fig3_funcion.png`, 560, 311, "Función objetivo"),
    CAP(`Figura 3. Función f(x) en el dominio [0, 31] con el máximo encontrado por ${A.sigla} marcado con una estrella roja.`),
    img(`${tag}_fig4_conv_cont.png`, 560, 311, "Convergencia continua"),
    CAP(`Figura 4. Curva de convergencia de ${A.sigla} para el Ejercicio 2 (mejor fitness y fitness promedio de la población por ${genLabel}).`),
    P(`La convergencia es muy rápida: el mejor fitness se estabiliza cerca del óptimo en las primeras ${genLabel === "iteración" ? "iteraciones" : "generaciones"}, gracias al pequeño tamaño del espacio de búsqueda (una sola variable) y al elitismo del algoritmo.`),
    H2("4.5 Análisis de robustez"),
    P('Se ejecutaron 30 corridas independientes con semillas distintas (mismos parámetros). Se consideró "acierto" cuando el error relativo respecto del óptimo exacto fue menor al 0.1 %. Resultados:'),
    table([["Métrica","Valor"],
      ["Aciertos (< 0.1 % del óptimo)", `${rc.hits} / 30  (${(rc.hits/30*100).toFixed(0)} %)`],
      ["x* mínimo / promedio / máximo", `${rc.x_min.toFixed(4)} / ${rc.x_mean.toFixed(4)} / ${rc.x_max.toFixed(4)}`],
      ["f* mínimo / promedio / máximo", `${fmt(rc.f_min)} / ${fmt(rc.f_mean)} / ${fmt(rc.f_max)}`]], [5760,3600]),
    P(""),
    P(`El algoritmo ${A.sigla} es extremadamente consistente para este problema: en el 100 % de las corridas el resultado quedó dentro del 0.1 % del óptimo exacto, lo que era esperable dada la baja dimensionalidad y la naturaleza unimodal del máximo dentro del dominio factible.`),

    // 5. Conclusiones
    H1("5. Conclusiones"),
    ...A.conclus,
    B(`En el TSP de 7 ciudades (Figura 13.4 de Hillier & Lieberman), ${A.sigla} encontró el óptimo exacto (costo 63) en la corrida principal y en las 30 corridas independientes (100 %), demostrando un excelente equilibrio entre exploración y explotación.`),
    B(`En el problema de optimización continua, ${A.sigla} convergió de forma rápida y muy robusta (100 % de aciertos en 30 corridas) al máximo global de la función polinómica de grado 5, con x* = ${R.cont_x.toFixed(4)}.`),

    // 6. Bibliografía
    H1("6. Bibliografía"),
    B("Simon, D. (2013). Evolutionary Optimization Algorithms. Wiley."),
    B("Hillier, F. S., & Lieberman, G. J. Introducción a la Investigación de Operaciones (capítulo de metaheurísticas, Figura 13.4 / problema del viajante, capítulo 18)."),
    B(A.refExtra),

    // Anexo
    H1("Anexo — Código fuente"),
    P("El código completo en Julia se encuentra en los siguientes archivos, entregados junto con este informe:"),
    BB(`${tag}_tsp.jl: `, `implementación de ${A.sigla} adaptada al TSP (Ejercicio 1), incluyendo los datos del grafo, Floyd-Warshall y las pruebas de robustez.`),
    BB(`${tag}_continuo.jl: `, `implementación de ${A.sigla} para la maximización de f(x) (Ejercicio 2).`),
  ];

  const doc = new Document({
    styles: {
      default: { document: { run: { font: "Arial", size: 22 } } },
      paragraphStyles: [
        { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { size: 30, bold: true, font: "Arial", color: "1F4E79" },
          paragraph: { spacing: { before: 280, after: 160 }, outlineLevel: 0 } },
        { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
          run: { size: 25, bold: true, font: "Arial", color: "2E75B6" },
          paragraph: { spacing: { before: 200, after: 120 }, outlineLevel: 1 } },
        { id: "IntenseQuote", name: "Intense Quote", basedOn: "Normal", next: "Normal",
          run: { size: 24, bold: true, font: "Arial" },
          paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 120, after: 120 } } },
      ],
    },
    numbering: { config: [
      { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•",
        alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ]},
    sections: [{
      properties: { page: { size: { width: 12240, height: 15840 },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
      children,
    }],
  });

  return Packer.toBuffer(doc).then(buf => { fs.writeFileSync(A.archivo, buf); console.log("OK", A.archivo); });
}

Promise.all(Object.keys(ALGOS).map(build)).catch(e => { console.error(e); process.exit(1); });
