# monitor_pines.py
# Lectura digital de GP16 y GP17: muestra si están en HIGH (1) o LOW (0)
# en función del tiempo. Raspberry Pi Pico 2 W, MicroPython.
#
# Gráfica: en Thonny abre View -> Plotter.

from machine import Pin
import time

MUESTREO_MS = 10    # cada cuánto se lee e imprime [ms]

# Entradas digitales. PULL_DOWN hace que un pin desconectado lea 0 en vez de
# valores al azar. Si tu señal ya tiene su propia resistencia, puedes quitarlo:
# Pin(16, Pin.IN)
gp16 = Pin(16, Pin.IN, Pin.PULL_DOWN)
gp17 = Pin(17, Pin.IN, Pin.PULL_DOWN)

print("Lectura GP16 / GP17 (Ctrl+C para detener)")

while True:
    e16 = gp16.value()   # 1 = HIGH (~3.3 V), 0 = LOW (~0 V)
    e17 = gp17.value()

    # El eje horizontal del Plotter es el tiempo (una línea cada MUESTREO_MS).
    # GP17 se dibuja desplazado +2 para que las curvas no se encimen:
    # GP16 va de 0 a 1, GP17 va de 2 a 3.
    print("GP16: {}  GP17: {}".format(e16, e17 + 2))

    time.sleep_ms(MUESTREO_MS)
