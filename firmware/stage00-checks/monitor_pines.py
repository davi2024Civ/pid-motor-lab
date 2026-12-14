# monitor_pines.py
# GP16 y GP17 como SALIDAS digitales: muestra si están en HIGH (1) o LOW (0)
# en función del tiempo. Raspberry Pi Pico 2 W, MicroPython.
#
# Gráfica: en Thonny abre View -> Plotter.

from machine import Pin
import time

gp16 = Pin(16, Pin.OUT, value=0)
gp17 = Pin(17, Pin.OUT, value=0)

# Patrón de prueba: cada cuántos ms cambia de estado cada pin
CAMBIO_GP16_MS = 500
CAMBIO_GP17_MS = 1000
MUESTREO_MS = 20        # cada cuánto se imprime una línea

t_inicio = time.ticks_ms()
ultimo16 = t_inicio
ultimo17 = t_inicio

print("Salidas GP16 / GP17 (Ctrl+C para detener)")

try:
    while True:
        ahora = time.ticks_ms()

        # Cambiar el estado de las salidas según el patrón
        if time.ticks_diff(ahora, ultimo16) >= CAMBIO_GP16_MS:
            gp16.toggle()
            ultimo16 = ahora
        if time.ticks_diff(ahora, ultimo17) >= CAMBIO_GP17_MS:
            gp17.toggle()
            ultimo17 = ahora

        # value() lee el nivel real del pin, no solo lo que le pedimos
        e16 = gp16.value()
        e17 = gp17.value()

        # El eje horizontal del Plotter es el tiempo (una línea cada MUESTREO_MS).
        # GP17 se dibuja desplazado +2 para que las dos curvas no se encimen:
        # GP16 va de 0 a 1, GP17 va de 2 a 3.
        print("GP16: {}  GP17: {}".format(e16, e17 + 2))

        time.sleep_ms(MUESTREO_MS)
except KeyboardInterrupt:
    gp16.value(0)
    gp17.value(0)
    print("Detenido. Salidas en LOW.")
