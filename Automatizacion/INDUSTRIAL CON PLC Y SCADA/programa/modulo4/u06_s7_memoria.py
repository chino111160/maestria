"""U6 — Siemens S7: direccionamiento, solapamiento de marcas y tipos de datos."""
import struct

M = bytearray(32)                                # área de marcas M (simulada)


def mw_escribir(byte, valor):                    # S7 es big-endian: MB10 es el byte ALTO de MW10
    M[byte:byte + 2] = struct.pack(">h", valor)


def mw_leer(byte):
    return struct.unpack(">h", M[byte:byte + 2])[0]


def bit(byte, n):
    return (M[byte] >> n) & 1


print("1) MW10 ocupa MB10 y MB11; MD10 ocupa MB10..MB13")
mw_escribir(10, 300)
print(f"   MW10 := 300 (16#{300:04X}) -> MB10 = {M[10]}, MB11 = {M[11]}")
print(f"   bits de MB11: " + " ".join(f"M11.{n}={bit(11, n)}" for n in range(8)))

print("\n2) El error clásico: usar MW10 y MW11 como si fueran independientes")
mw_escribir(11, 5)
print(f"   MW11 := 5 -> MW10 ahora vale {mw_leer(10)} (antes 300). Se pisaron el byte 11.")
print("   Regla: las palabras van en direcciones pares y separadas: MW10, MW12, MW14...;")
print("   los dobles: MD20, MD24, MD28... Mejor aún: usar DB optimizados con nombres simbólicos.")

print("\n3) Un REAL (IEEE 754, 32 bits) en MD20")
M[20:24] = struct.pack(">f", 3.75)
print(f"   MD20 := 3.75 -> bytes {M[20:24].hex(' ').upper()} ; leído como DINT = {struct.unpack('>i', M[20:24])[0]}")
print("   Leer un REAL como entero (o al revés) no da error: da basura. Por eso existen las")
print("   conversiones explícitas (CONV, NORM_X/SCALE_X, ROUND, TRUNC).")

print("\n4) Tipos de datos más usados en S7-1200")
tipos = [("BOOL", "1 bit", "0/1"), ("BYTE", "8 bits", "16#00..16#FF"), ("WORD", "16 bits", "patrón de bits"),
         ("INT", "16 bits", "-32768..32767"), ("DINT", "32 bits", "±2 147 483 647"),
         ("REAL", "32 bits", "±3.4e38, ~7 cifras"), ("LREAL", "64 bits", "~15 cifras"),
         ("TIME", "32 bits", "ms con signo, T#24D20H31M23S647MS máx.")]
for n, tam, rango in tipos:
    print(f"   {n:6} {tam:8} {rango}")

print("\n5) Desbordamiento de INT: el contador de piezas que «se vuelve negativo»")
x = 32760
for _ in range(10):
    x = struct.unpack(">h", struct.pack(">H", (x + 1) & 0xFFFF))[0]
print(f"   32760 + 10 en INT = {x}. Para contadores de producción usar DINT (o UDINT).")

print("\n6) Precisión de REAL: sumar 0.1 L un millón de veces (totalizador mal hecho)")
tot = 0.0
for _ in range(1_000_000):
    tot = struct.unpack(">f", struct.pack(">f", tot + 0.1))[0]
print(f"   resultado en REAL = {tot:,.1f} L (debía ser 100,000.0). Con LREAL el error es despreciable.")
