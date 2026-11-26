# Referencia (oráculo) del proyecto final

Copia sin cambios del firmware verificado de la Práctica 5, Parte 2 (practica_5/02_clase2, main/main.c, 330 líneas).
Sirve para obtener la salida correcta con el guion de estímulos de docs/01-diseno.md §4 y compararla con el firmware de la IA.

Compilar (PowerShell, ESP-IDF v5.5.6):

    $env:IDF_TOOLS_PATH = "C:\Espressif\tools_v5.5"; . C:\esp\v5.5\esp-idf\export.ps1
    idf.py set-target esp32; idf.py build      # build\ es un enlace a C:\b\ref

Simular: abrir esta carpeta en VS Code -> F1 -> Wokwi: Start Simulator, y en otra terminal
python ..\scripts\capturar_serie.py --puerto 4001 --segundos 150 --salida ..\docs\evidencia\referencia.
