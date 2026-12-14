# stream_encoder.py
# Envía CONTINUAMENTE los cambios de los canales A y B del encoder, sin huecos.
# Raspberry Pi Pico 2 W, MicroPython. Se usa con tools/visor_tiempo_real.py en la PC.
#
# Conexión:  encoder A -> GP16,  encoder B -> GP17  (deben ser pines consecutivos)
#
# Diferencia con captura_encoder.py:
#   captura_encoder.py MUESTREA (pregunta el estado cada 100 us) y envía cuadros
#   de 200 ms, con huecos entre cuadros.
#   Este programa usa INTERRUPCIONES: el hardware avisa en cada flanco de A o B,
#   así que no se pierde ningún cambio aunque el Pico esté ocupado enviando datos.
#
# Cada 20 ms envía una línea:
#     E <t_ahora_us> <posicion> <invalidas> <perdidos> <estado> t,s t,s ...
#   estado = estado actual de A y B: bit 0 = A, bit 1 = B  (0..3)
#   t,s    = cada cambio: instante [us] (time.ticks_us, da la vuelta cada 2^30 us)
#            y el nuevo estado

from machine import Pin, mem32
import array
import micropython
import time

micropython.alloc_emergency_exception_buf(100)   # para ver errores dentro de la interrupción

PIN_A = 16
SIO_GPIO_IN = 0xD0000004     # registro con el estado de todos los pines a la vez
PERIODO_ENVIO_MS = 20
TAM = 2048                   # capacidad de la cola de eventos

# Decodificación de cuadratura: TABLA[anterior*4 + actual]
#   1 -> +1,  255 -> -1,  0 -> sin cambio,  2 -> inválido (cambiaron A y B a la vez)
TABLA = bytes((0, 1, 255, 2,
               255, 0, 2, 1,
               1, 2, 0, 255,
               2, 255, 1, 0))

# Cola circular: la interrupción escribe, el bucle principal lee.
t_cola = array.array("i", [0] * TAM)
s_cola = bytearray(TAM)
cabeza = 0          # total de eventos escritos (lo modifica solo la interrupción)
posicion = 0
invalidas = 0
estado = 0


def al_cambiar(pin):
    # Interrupción "dura": se ejecuta de inmediato, así que no puede crear objetos
    # nuevos (nada de listas, strings ni floats). Solo enteros pequeños y arreglos ya creados.
    global cabeza, posicion, invalidas, estado
    s = (mem32[SIO_GPIO_IN] >> PIN_A) & 3      # A y B leídos en el mismo instante
    if s == estado:
        return
    paso = TABLA[estado * 4 + s]
    if paso == 1:
        posicion += 1
    elif paso == 255:
        posicion -= 1
    elif paso == 2:
        invalidas += 1
    estado = s
    i = cabeza % TAM
    t_cola[i] = time.ticks_us()
    s_cola[i] = s
    cabeza += 1


pin_a = Pin(PIN_A, Pin.IN, Pin.PULL_UP)
pin_b = Pin(PIN_A + 1, Pin.IN, Pin.PULL_UP)
estado = (mem32[SIO_GPIO_IN] >> PIN_A) & 3
flancos = Pin.IRQ_RISING | Pin.IRQ_FALLING
pin_a.irq(handler=al_cambiar, trigger=flancos, hard=True)
pin_b.irq(handler=al_cambiar, trigger=flancos, hard=True)

cola = 0            # próximo evento por enviar
perdidos = 0

while True:
    time.sleep_ms(PERIODO_ENVIO_MS)
    fin = cabeza                         # copia: la interrupción puede seguir sumando
    if fin - cola > TAM:                 # la cola se llenó antes de poder enviar
        perdidos += fin - cola - TAM
        cola = fin - TAM
    partes = []
    while cola < fin:
        i = cola % TAM
        partes.append("{},{}".format(t_cola[i], s_cola[i]))
        cola += 1
    print("E", time.ticks_us(), posicion, invalidas, perdidos, estado, " ".join(partes))
