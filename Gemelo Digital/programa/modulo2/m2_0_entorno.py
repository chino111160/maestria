# Verificacion del entorno (lo que se comprueba en la primera celda de un notebook de Colab)
import sys, platform
import numpy, pandas, scipy, simpy
print("Python  :", sys.version.split()[0], "|", platform.system())
for m in (simpy, numpy, pandas, scipy):
    print(f"{m.__name__:<7}:", m.__version__)
import simpy
env = simpy.Environment()
env.process((lambda e: (yield e.timeout(3)))(env))
env.run()
print("Prueba rapida de SimPy: el reloj avanzo hasta", env.now)
