# captura_encoder.py
# Captura rápida de los canales A y B del encoder, como un analizador lógico.
# Raspberry Pi Pico 2 W, MicroPython. Se usa junto con tools/visor_encoder.py en la PC.
#
# Conexión:  encoder A -> GP16,  encoder B -> GP17  (deben ser pines consecutivos)
#
# Cada "cuadro" tiene N muestras tomadas cada PERIODO_US microsegundos.
# Se envía por USB como una línea de texto:
#     F <dt_real_us> <N caracteres>
# Cada carácter es '0', '1', '2' o '3' = estado de los dos pines:
#     bit 0 = A (GP16),  bit 1 = B (GP17)
#     '0' -> A=0 B=0   '1' -> A=1 B=0   '2' -> A=0 B=1   '3' -> A=1 B=1

from machine import Pin, mem32
import time

PIN_A = 16              # B es PIN_A + 1
N = 2000                # muestras por cuadro
PERIODO_US = 100        # tiempo entre muestras -> ventana de N × PERIODO_US = 200 ms

# PULL_UP: muchos encoders Hall tienen salida de "colector abierto": solo
# pueden bajar la línea a 0 V y necesitan una resistencia que la suba a 3.3 V.
# Si el encoder ya trae sus resistencias, el pull-up interno no estorba.
Pin(PIN_A, Pin.IN, Pin.PULL_UP)
Pin(PIN_A + 1, Pin.IN, Pin.PULL_UP)

# Registro GPIO_IN del bloque SIO: un solo número de 32 bits con el estado de
# TODOS los pines. Leerlo una vez da A y B en el MISMO instante, lo cual importa
# en un encoder de cuadratura: si se leyeran por separado, un cambio entre las
# dos lecturas daría un estado falso.
SIO_GPIO_IN = 0xD0000004

buf = bytearray(N)


def capturar():
    """Llena buf con N muestras espaciadas PERIODO_US. Devuelve el dt real medio [us]."""
    t0 = time.ticks_us()
    t_siguiente = t0
    for i in range(N):
        # esperar hasta el instante de la siguiente muestra
        while time.ticks_diff(time.ticks_us(), t_siguiente) < 0:
            pass
        estado = (mem32[SIO_GPIO_IN] >> PIN_A) & 0b11
        buf[i] = 48 + estado            # 48 = código ASCII de '0'
        t_siguiente = time.ticks_add(t_siguiente, PERIODO_US)
    total = time.ticks_diff(time.ticks_us(), t0)
    return total / N


while True:
    dt = capturar()
    # Si dt sale mayor que PERIODO_US, el bucle no alcanzó a muestrear tan rápido.
    print("F", "{:.2f}".format(dt), str(buf, "ascii"))
