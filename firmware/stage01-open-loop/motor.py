# motor.py
# Control del motor en LAZO ABIERTO: adelante / atrás con potencia de 0 a 100 %.
# Raspberry Pi Pico 2 W, MicroPython, driver TB6612FNG (canal B).
#
# Conexión:
#   GP5 -> PWMB   (velocidad: señal PWM)
#   GP7 -> BIN1   (sentido)
#   GP6 -> BIN2   (sentido)
#   STBY -> 3.3 V, o a un GPIO (ver PIN_STBY). Si STBY está en LOW, el motor NO se mueve.
#
# Cómo usarlo en Thonny:
#   1. Abre este archivo y pulsa Run (F5). No mueve nada solo.
#   2. En la consola (Shell) escribe órdenes como:
#        adelante(40)     -> gira en un sentido al 40 %
#        atras(40)        -> gira en el otro sentido al 40 %
#        mover(-25)       -> potencia con signo: + adelante, - atrás
#        parar()          -> deja el motor libre (se detiene por fricción)
#        frenar()         -> frena en corto (se detiene rápido)
#        prueba()         -> secuencia de prueba automática
#
# Tabla de verdad del TB6612FNG (de su hoja de datos):
#   BIN1 BIN2 PWMB | motor
#    H    L    H   | gira en un sentido
#    L    H    H   | gira en el otro sentido
#    H    H    x   | freno en corto (los dos bornes del motor unidos)
#    L    L    x   | parado, libre
#    con PWMB en L | freno en corto durante esa parte del ciclo
# El PWM alterna muy rápido entre "girar" y "frenar"; el porcentaje del tiempo
# que pasa en "girar" (duty cycle) fija el voltaje promedio que recibe el motor.

from machine import Pin, PWM
import time

PIN_PWM = 5          # PWMB
PIN_IN1 = 7          # BIN1
PIN_IN2 = 6          # BIN2
PIN_STBY = None      # si STBY va a un GPIO, pon aquí su número; si va a 3.3 V, deja None
FREC_PWM = 20000   # 20 kHz: por encima de lo audible (con frecuencias bajas el motor "chilla")


class Motor:
    def __init__(self, pin_pwm, pin_in1, pin_in2, pin_stby=None, frec=FREC_PWM):
        self.in1 = Pin(pin_in1, Pin.OUT, value=0)
        self.in2 = Pin(pin_in2, Pin.OUT, value=0)
        self.pwm = PWM(Pin(pin_pwm))
        self.pwm.freq(frec)
        self.pwm.duty_u16(0)
        self.stby = Pin(pin_stby, Pin.OUT, value=1) if pin_stby is not None else None
        self.potencia = 0

    def mover(self, potencia):
        """potencia de -100 a 100 [%]: el signo es el sentido de giro."""
        p = max(-100, min(100, potencia))

        # Invertir el sentido de golpe provoca un pico de corriente grande:
        # el motor todavía gira y su fuerza contraelectromotriz se SUMA al voltaje aplicado.
        if p * self.potencia < 0:
            self.parar()
            time.sleep_ms(150)

        self.pwm.duty_u16(0)                 # primero quitar potencia, luego cambiar el sentido
        if p > 0:
            self.in1.value(1)
            self.in2.value(0)
        elif p < 0:
            self.in1.value(0)
            self.in2.value(1)
        else:
            self.in1.value(0)
            self.in2.value(0)
        self.pwm.duty_u16(int(abs(p) * 65535 // 100))   # 0..100 % -> 0..65535
        self.potencia = p

    def parar(self):
        """Motor libre: se detiene solo por fricción."""
        self.pwm.duty_u16(0)
        self.in1.value(0)
        self.in2.value(0)
        self.potencia = 0

    def frenar(self):
        """Freno en corto: los dos bornes unidos. La fuerza contraelectromotriz
        hace circular corriente que se opone al giro, y el motor se detiene rápido."""
        self.in1.value(1)
        self.in2.value(1)
        self.pwm.duty_u16(65535)
        self.potencia = 0


motor = Motor(PIN_PWM, PIN_IN1, PIN_IN2, PIN_STBY)


# Atajos para escribir en la consola de Thonny
def mover(potencia):
    motor.mover(potencia)
    print("potencia:", motor.potencia, "%")


def adelante(potencia=50):
    mover(abs(potencia))


def atras(potencia=50):
    mover(-abs(potencia))


def parar():
    motor.parar()
    print("parado (libre)")


def frenar():
    motor.frenar()
    print("frenado")


def prueba():
    """Secuencia corta para comprobar el cableado: adelante, parar, atrás, frenar."""
    pasos = [
        ("adelante 30 %", 30, 1500),
        ("adelante 60 %", 60, 1500),
        ("parar (libre)", 0, 1500),
        ("atrás 30 %", -30, 1500),
        ("atrás 60 %", -60, 1500),
    ]
    try:
        for nombre, p, ms in pasos:
            print(nombre)
            motor.mover(p)
            time.sleep_ms(ms)
        print("frenar")
        motor.frenar()
        time.sleep_ms(500)
    finally:
        motor.parar()           # pase lo que pase (incluso Ctrl+C), dejar el motor quieto
        print("fin de la prueba: motor parado")


print("Motor listo (canal B: PWMB=GP{}, BIN1=GP{}, BIN2=GP{}).".format(PIN_PWM, PIN_IN1, PIN_IN2))
print("Órdenes: adelante(40)  atras(40)  mover(-25)  parar()  frenar()  prueba()")
