"""visor_encoder.py — Visor tipo analizador lógico para los canales A y B del encoder.

Recibe los cuadros que envía firmware/stage00-checks/captura_encoder.py por USB
y dibuja A y B en función del tiempo, con un resumen de la decodificación de cuadratura.

Uso (en la PC, con Thonny CERRADO para que el puerto esté libre):
    py tools/visor_encoder.py            # busca el Pico automáticamente
    py tools/visor_encoder.py COM5       # puerto indicado a mano
    py tools/visor_encoder.py --demo     # sin Pico: señal simulada para probar el visor
"""

import sys
import time

import matplotlib.pyplot as plt
import numpy as np

# ---------------------------------------------------------------------------
# Decodificación de cuadratura
# estado = (B << 1) | A.  Con A adelantado a B, la secuencia es 0 -> 1 -> 3 -> 2 -> 0
# (es un código Gray: en cada paso cambia UN solo bit).
# TABLA[anterior * 4 + actual] = +1 (un sentido), -1 (el otro), 0 (sin cambio)
# Un salto 0<->3 o 1<->2 cambia los DOS bits: es inválido, significa que se perdió
# al menos un estado intermedio porque el muestreo fue demasiado lento.
# ---------------------------------------------------------------------------
INVALIDO = 99
TABLA = [
    0, +1, -1, INVALIDO,   # desde 0
    -1, 0, INVALIDO, +1,   # desde 1
    +1, INVALIDO, 0, -1,   # desde 2
    INVALIDO, -1, +1, 0,   # desde 3
]


def decodificar(estados):
    """Devuelve (cuentas netas, transiciones válidas, transiciones inválidas)."""
    netas = validas = invalidas = 0
    for previo, actual in zip(estados[:-1], estados[1:]):
        paso = TABLA[previo * 4 + actual]
        if paso == INVALIDO:
            invalidas += 1
        elif paso != 0:
            netas += paso
            validas += 1
    return netas, validas, invalidas


# ---------------------------------------------------------------------------
# Fuentes de datos
# ---------------------------------------------------------------------------
def buscar_pico():
    from serial.tools import list_ports
    for p in list_ports.comports():
        if p.vid == 0x2E8A:          # ID USB de Raspberry Pi
            return p.device
    return None


def cuadros_serial(puerto):
    import serial
    with serial.Serial(puerto, 115200, timeout=2) as s:
        print(f"Leyendo {puerto}. Cierra la ventana para salir.")
        while True:
            linea = s.readline().decode("ascii", errors="ignore").strip()
            partes = linea.split()
            if len(partes) != 3 or partes[0] != "F":
                continue                     # líneas que no son cuadros (p. ej. mensajes)
            try:
                dt = float(partes[1])
                estados = np.frombuffer(partes[2].encode("ascii"), dtype=np.uint8) - 48
            except ValueError:
                continue
            if estados.max(initial=0) > 3:
                continue                     # cuadro corrupto
            yield dt, estados


def cuadros_demo(n=2000, dt=100.0):
    """Encoder simulado: velocidad que sube, baja y cambia de sentido."""
    fase = 0.0
    t = 0.0
    while True:
        estados = np.empty(n, dtype=np.uint8)
        for i in range(n):
            vel = 300 * np.sin(2 * np.pi * 0.2 * t)          # cuentas por segundo
            fase += vel * dt * 1e-6
            paso = int(np.floor(fase)) % 4                    # 0,1,2,3 en orden de cuadratura
            estados[i] = (0, 1, 3, 2)[paso]
            t += dt * 1e-6
        time.sleep(0.05)
        yield dt, estados


# ---------------------------------------------------------------------------
# Gráfica
# ---------------------------------------------------------------------------
def main():
    args = sys.argv[1:]
    if "--demo" in args:
        fuente = cuadros_demo()
        nombre = "simulación"
    else:
        puerto = args[0] if args else buscar_pico()
        if puerto is None:
            sys.exit("No encontré el Pico. Conéctalo, cierra Thonny, o indica el puerto: "
                     "py tools/visor_encoder.py COM5")
        fuente = cuadros_serial(puerto)
        nombre = puerto

    plt.ion()
    fig, ax = plt.subplots(figsize=(11, 4.5))
    fig.canvas.manager.set_window_title(f"Encoder A/B — {nombre}")
    linea_a, = ax.step([], [], where="post", lw=1.6, color="#1f77b4")
    linea_b, = ax.step([], [], where="post", lw=1.6, color="#d62728")
    ax.set_yticks([0, 1, 1.5, 2.5])
    ax.set_yticklabels(["A (GP16) = 0", "A (GP16) = 1", "B (GP17) = 0", "B (GP17) = 1"])
    ax.set_ylim(-0.3, 2.8)
    ax.set_xlabel("tiempo [ms]")
    ax.grid(True, axis="x", alpha=0.3)
    texto = ax.text(0.0, 1.03, "", transform=ax.transAxes, fontsize=10, family="monospace")
    fig.tight_layout()
    fig.subplots_adjust(top=0.88)          # espacio para el texto de resumen

    for dt, estados in fuente:
        if not plt.fignum_exists(fig.number):
            break
        t_ms = np.arange(len(estados)) * dt / 1000.0
        a = estados & 1
        b = (estados >> 1) & 1
        linea_a.set_data(t_ms, a)
        linea_b.set_data(t_ms, b + 1.5)          # B dibujado más arriba
        ax.set_xlim(0, t_ms[-1] if len(t_ms) > 1 else 1)

        netas, validas, invalidas = decodificar(estados.tolist())
        ventana_s = len(estados) * dt * 1e-6
        sentido = "A adelanta a B (+)" if netas > 0 else "B adelanta a A (−)" if netas < 0 else "quieto"
        texto.set_text(
            f"dt = {dt:.1f} µs   ventana = {ventana_s * 1000:.0f} ms   "
            f"cuentas = {netas:+d}  ({netas / ventana_s:+.0f} cuentas/s)   "
            f"{sentido}   inválidas = {invalidas}"
        )
        texto.set_color("#d62728" if invalidas else "black")
        plt.pause(0.001)


if __name__ == "__main__":
    main()
