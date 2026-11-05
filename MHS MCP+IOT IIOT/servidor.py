from mcp.server.mcpserver import MCPServer
import random

# Inicializa el servidor MCPServer
mcp = MCPServer("AsistenteLocal")

@mcp.tool()
def obtener_clima(ciudad: str) -> str:
    """Consulta el clima actual de una ciudad específica."""
    # Simulación de datos climáticos
    estados = ["Soleado", "Lluvioso", "Nublado", "Tormenta"]
    temp = random.randint(12, 32)
    estado = random.choice(estados)
    return f"El clima en {ciudad} es {estado} con una temperatura de {temp}°C."

@mcp.tool()
def guardar_nota(titulo: str, contenido: str) -> str:
    """Guarda una nota de texto en el disco local."""
    filename = f"{titulo.lower().replace(' ', '_')}.txt"
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(contenido)
        return f"Nota '{titulo}' guardada exitosamente como {filename}."
    except Exception as e:
        return f"Error al guardar la nota: {str(e)}"

if __name__ == "__main__":
    # Ejecuta el servidor en modo STDIO (estándar para integraciones MCP)
    mcp.run()
