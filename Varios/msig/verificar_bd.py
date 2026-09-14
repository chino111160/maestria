import sqlite3

conn = sqlite3.connect('edcee.db')
cursor = conn.cursor()

# Obtener todas las tablas
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("\n✅ TABLAS EN LA BASE DE DATOS:")
for t in tables:
    # Contar registros en cada tabla
    table_name = t[0]
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    print(f"   • {table_name}: {count} registros")

print("\n✅ VISTAS EN LA BASE DE DATOS:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='view'")
views = cursor.fetchall()
for v in views:
    print(f"   • {v[0]}")

print("\n✅ ÍNDICES EN LA BASE DE DATOS:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%'")
indices = cursor.fetchall()
print(f"   Total: {len(indices)} índices")

conn.close()
print("\n✨ Base de datos verificada correctamente!")
