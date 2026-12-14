# monitor_pines.py
# Monitor en tiempo real de GP16 y GP17 — Raspberry Pi Pico 2 W, MicroPython
#
# IMPORTANTE: GP16 y GP17 son pines DIGITALES. No tienen ADC, así que el Pico
# no puede medir su voltaje analógico. Solo puede leer un nivel lógico:
#   1 -> el pin está cerca de 3.3 V
#   0 -> el pin está cerca de 0 V
# (Los únicos pines con ADC son GP26, GP27 y GP28.)
#
# Truco para estimar el voltaje PROMEDIO (útil si la señal es PWM):
# leer el pin muchas veces y calcular qué fracción de las lecturas fue 1.
#   voltaje promedio ≈ 3.3 V × (lecturas en 1) / (lecturas totales)
# Con una señal fija da 0.00 V o 3.30 V; con PWM da ≈ duty × 3.3 V.
#
# Para ver la gráfica en Thonny: menú View -> Plotter.

from machine import Pin
import time

VREF = 3.3          # voltaje de un "1" lógico en el Pico [V]
MUESTRAS = 2000     # lecturas por ventana para promediar
PERIODO_MS = 100    # pausa entre líneas impresas [ms]

# PULL_DOWN: si el pin queda desconectado ("flotando"), lee 0 en vez de
# valores aleatorios. Es una resistencia interna débil (~50 kΩ), así que no
# afecta a una señal que esté conectada y activa.
gp16 = Pin(16, Pin.IN, Pin.PULL_DOWN)
gp17 = Pin(17, Pin.IN, Pin.PULL_DOWN)


def leer_promedios(n):
    """Lee ambos pines n veces y devuelve el voltaje promedio estimado de cada uno."""
    leer16 = gp16.value     # guardar el método en una variable local
    leer17 = gp17.value     # hace el bucle más rápido en MicroPython
    altos16 = 0
    altos17 = 0
    for _ in range(n):
        altos16 += leer16()
        altos17 += leer17()
    return VREF * altos16 / n, VREF * altos17 / n


print("Monitor GP16 / GP17 (voltaje promedio estimado). Ctrl+C para detener.")

dt_us = 0
try:
    while True:
        t0 = time.ticks_us()
        v16, v17 = leer_promedios(MUESTRAS)
        dt_us = time.ticks_diff(time.ticks_us(), t0)

        # Formato "nombre: valor" -> el Plotter de Thonny dibuja una curva por valor
        print("GP16_V: {:.2f}  GP17_V: {:.2f}".format(v16, v17))

        time.sleep_ms(PERIODO_MS)
except KeyboardInterrupt:
    # Dato útil para la Etapa 2: ¿qué tan rápido muestrea MicroPython?
    if dt_us > 0:
        print("Detenido. Última ventana: {} lecturas en {} us -> {:.0f} kHz por pin".format(
            MUESTRAS, dt_us, MUESTRAS / dt_us * 1000))
