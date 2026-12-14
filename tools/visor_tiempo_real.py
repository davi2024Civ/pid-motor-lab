"""visor_tiempo_real.py — Visor continuo del encoder: A, B y posición en tiempo real.

Recibe los eventos que envía firmware/stage00-checks/stream_encoder.py y dibuja,
desplazándose con el tiempo (el instante actual queda a la derecha):
    arriba: los canales A y B (0/1)
    abajo:  la posición en cuentas (sube en un sentido de giro, baja en el otro)

Uso (con Thonny CERRADO para que el puerto esté libre):
    py tools/visor_tiempo_real.py            # busca el Pico automáticamente
    py tools/visor_tiempo_real.py COM5       # puerto indicado a mano
    py tools/visor_tiempo_real.py --demo     # sin Pico: giro simulado izquierda/derecha

Teclas en la ventana:
    espacio  pausar / continuar (en pausa puedes usar la lupa para hacer zoom)
    + / -    acercar / alejar la ventana de tiempo
"""

import bisect
import math
import sys
import time

import matplotlib.pyplot as plt

PERIODO_TICKS = 2 ** 30          # time.ticks_us() del Pico da la vuelta aquí
VENTANAS_S = [0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10]
HISTORIA_S = max(VENTANAS_S)
VENTANA_INICIAL_S = 2           # ventana de tiempo al abrir (uno de VENTANAS_S)

# Decodificación de cuadratura. estado = (B << 1) | A; con A adelantado a B la
# secuencia es 0 -> 1 -> 3 -> 2 -> 0. TABLA[anterior*4 + actual] = +1, -1, 0
# o None si cambiaron A y B a la vez (inválido: se perdió un estado intermedio).
TABLA = [0, +1, -1, None,
         -1, 0, None, +1,
         +1, None, 0, -1,
         None, -1, +1, 0]


# ---------------------------------------------------------------------------
# Fuentes de líneas: el Pico por USB, o una simulación con el mismo formato
# ---------------------------------------------------------------------------
class FuenteSerial:
    def __init__(self, puerto):
        import serial
        self.s = serial.Serial(puerto, 115200, timeout=0)
        self.resto = b""

    def leer(self):
        datos = self.s.read(self.s.in_waiting or 1)
        if not datos:
            return []
        self.resto += datos
        *lineas, self.resto = self.resto.split(b"\n")
        return [l.decode("ascii", errors="ignore").strip() for l in lineas]


class FuenteDemo:
    """Simula girar el eje a mano: hacia un lado, pausa, hacia el otro lado."""

    def __init__(self):
        self.t0 = time.perf_counter()
        self.t_sim = 0.0
        self.fase = 0.0
        self.estado = 0
        self.pos = 0
        self.tick0 = PERIODO_TICKS - 3_000_000     # empieza cerca de la vuelta del contador

    def _ticks(self, t):
        return (self.tick0 + int(t * 1e6)) % PERIODO_TICKS

    @staticmethod
    def velocidad(t):
        """cuentas/s: 4 s girando a un lado, 1 s quieto, 4 s al otro lado, 1 s quieto."""
        c = t % 10
        if c < 4:
            return 600 * math.sin(math.pi * c / 4)
        if 5 <= c < 9:
            return -600 * math.sin(math.pi * (c - 5) / 4)
        return 0.0

    def leer(self):
        t_real = time.perf_counter() - self.t0
        lineas = []
        while self.t_sim + 0.02 <= t_real:
            eventos = []
            dt = 1e-4
            for k in range(200):                          # 20 ms en pasos de 100 us
                t = self.t_sim + k * dt
                self.fase += self.velocidad(t) * dt
                nuevo = (0, 1, 3, 2)[math.floor(self.fase) % 4]
                if nuevo != self.estado:
                    self.pos += TABLA[self.estado * 4 + nuevo]
                    self.estado = nuevo
                    eventos.append(f"{self._ticks(t)},{nuevo}")
            self.t_sim += 0.02
            lineas.append(f"E {self._ticks(self.t_sim)} {self.pos} 0 0 {self.estado} " + " ".join(eventos))
        return lineas


def buscar_pico():
    from serial.tools import list_ports
    for p in list_ports.comports():
        if p.vid == 0x2E8A:                  # ID USB de Raspberry Pi
            return p.device
    return None


# ---------------------------------------------------------------------------
# Datos: eventos con tiempo continuo (sin la vuelta del contador del Pico)
# ---------------------------------------------------------------------------
class Datos:
    def __init__(self):
        self.t = []          # instante de cada evento [s]
        self.s = []          # estado (0..3) tras cada evento
        self.pos = []        # posición tras cada evento [cuentas], contada desde que abriste el visor
        self.ahora = None    # instante actual del Pico [s]
        self._ultimo_tick = None
        self._t_acum = 0.0
        self.invalidas_pc = 0
        self.invalidas_pico = 0
        self.perdidos = 0

    def _a_segundos(self, tick):
        """Convierte ticks_us del Pico a segundos continuos, corrigiendo la vuelta del contador."""
        if self._ultimo_tick is None:
            self._ultimo_tick = tick
        delta = (tick - self._ultimo_tick + PERIODO_TICKS // 2) % PERIODO_TICKS - PERIODO_TICKS // 2
        self._ultimo_tick = tick
        self._t_acum += delta * 1e-6
        return self._t_acum

    def _agregar(self, t, s):
        if self.s:
            paso = TABLA[self.s[-1] * 4 + s]
            if paso is None:
                self.invalidas_pc += 1
                paso = 0
            pos = self.pos[-1] + paso
        else:
            pos = 0
        self.t.append(t)
        self.s.append(s)
        self.pos.append(pos)

    def procesar(self, linea):
        partes = linea.split()
        if len(partes) < 6 or partes[0] != "E":
            return
        try:
            t_ahora = int(partes[1])
            self.invalidas_pico = int(partes[3])
            self.perdidos = int(partes[4])
            estado_actual = int(partes[5])
            eventos = [tuple(int(x) for x in e.split(",")) for e in partes[6:]]
        except ValueError:
            return                                   # línea cortada o corrupta
        for tick, s in eventos:
            self._agregar(self._a_segundos(tick), s)
        self.ahora = self._a_segundos(t_ahora)
        if not self.s:                               # aún sin eventos: fijar el estado inicial
            self._agregar(self.ahora, estado_actual)
        self._recortar()

    def _recortar(self):
        corte = bisect.bisect_left(self.t, self.ahora - HISTORIA_S) - 1
        if corte > 1000:                             # recortar de vez en cuando, no en cada línea
            del self.t[:corte], self.s[:corte], self.pos[:corte]

    def ventana(self, ancho):
        """Datos para dibujar escalones entre (ahora - ancho) y ahora, con x relativo a ahora."""
        if not self.s or self.ahora is None:
            return [], [], [], []
        inicio = self.ahora - ancho
        i = max(bisect.bisect_right(self.t, inicio) - 1, 0)
        x = [max(self.t[i], inicio)] + self.t[i + 1:] + [self.ahora]
        s = self.s[i:] + [self.s[-1]]
        p = self.pos[i:] + [self.pos[-1]]
        x = [v - self.ahora for v in x]
        return x, s, p, inicio

    def velocidad(self, intervalo=0.2):
        """Cuentas por segundo en el último intervalo."""
        if not self.s:
            return 0.0
        j = max(bisect.bisect_right(self.t, self.ahora - intervalo) - 1, 0)
        return (self.pos[-1] - self.pos[j]) / intervalo


# ---------------------------------------------------------------------------
# Gráfica
# ---------------------------------------------------------------------------
def main():
    args = sys.argv[1:]
    if "--demo" in args:
        fuente, nombre = FuenteDemo(), "simulación"
    else:
        puerto = args[0] if args else buscar_pico()
        if puerto is None:
            sys.exit("No encontré el Pico. Conéctalo, cierra Thonny, o indica el puerto: "
                     "py tools/visor_tiempo_real.py COM5")
        fuente, nombre = FuenteSerial(puerto), puerto

    datos = Datos()
    estado_ui = {"pausa": False, "iv": VENTANAS_S.index(VENTANA_INICIAL_S)}

    plt.ion()
    fig, (ax_ab, ax_pos) = plt.subplots(2, 1, sharex=True, figsize=(12, 7),
                                        gridspec_kw={"height_ratios": [1, 1.3]})
    fig.canvas.manager.set_window_title(f"Encoder en tiempo real — {nombre}")

    linea_a, = ax_ab.step([], [], where="post", lw=1.5, color="#1f77b4")
    linea_b, = ax_ab.step([], [], where="post", lw=1.5, color="#d62728")
    ax_ab.set_yticks([0, 1, 1.5, 2.5])
    ax_ab.set_yticklabels(["A (GP16) = 0", "A = 1", "B (GP17) = 0", "B = 1"])
    ax_ab.set_ylim(-0.3, 2.8)
    ax_ab.grid(True, axis="x", alpha=0.3)

    linea_pos, = ax_pos.step([], [], where="post", lw=1.8, color="#2ca02c")
    ax_pos.set_ylabel("posición [cuentas]")
    ax_pos.set_xlabel("tiempo [s]  (0 = ahora)")
    ax_pos.grid(True, alpha=0.3)

    texto = fig.text(0.01, 0.975, "", fontsize=10.5, family="monospace", va="top")
    ayuda = fig.text(0.99, 0.975, "espacio: pausa   + / −: zoom de tiempo",
                     fontsize=9, color="gray", ha="right", va="top")
    fig.tight_layout(rect=(0, 0, 1, 0.93))

    def tecla(ev):
        if ev.key == " ":
            estado_ui["pausa"] = not estado_ui["pausa"]
            ayuda.set_text("EN PAUSA — usa la lupa para hacer zoom · espacio: continuar"
                           if estado_ui["pausa"] else "espacio: pausa   + / −: zoom de tiempo")
            fig.canvas.draw_idle()
        elif ev.key in ("+", "="):
            estado_ui["iv"] = max(estado_ui["iv"] - 1, 0)
        elif ev.key in ("-", "_"):
            estado_ui["iv"] = min(estado_ui["iv"] + 1, len(VENTANAS_S) - 1)

    fig.canvas.mpl_connect("key_press_event", tecla)

    while plt.fignum_exists(fig.number):
        for l in fuente.leer():
            datos.procesar(l)

        if not estado_ui["pausa"] and datos.ahora is not None:
            ancho = VENTANAS_S[estado_ui["iv"]]
            x, s, p, _ = datos.ventana(ancho)
            linea_a.set_data(x, [v & 1 for v in s])
            linea_b.set_data(x, [((v >> 1) & 1) + 1.5 for v in s])
            linea_pos.set_data(x, p)
            ax_pos.set_xlim(-ancho, 0)
            if p:
                lo, hi = min(p), max(p)
                margen = max(2, 0.1 * (hi - lo))
                ax_pos.set_ylim(lo - margen, hi + margen)

            vel = datos.velocidad()
            if vel > 1:
                sentido, color = "sentido +  (A adelanta a B)", "#2ca02c"
            elif vel < -1:
                sentido, color = "sentido −  (B adelanta a A)", "#ff7f0e"
            else:
                sentido, color = "quieto", "black"
            invalidas = datos.invalidas_pico
            texto.set_text(
                f"posición: {datos.pos[-1] if datos.pos else 0:+d} cuentas   "
                f"velocidad: {vel:+.0f} cuentas/s   {sentido}\n"
                f"ventana: {ancho:g} s   inválidas: {invalidas}   perdidos: {datos.perdidos}"
            )
            texto.set_color(color if not (invalidas or datos.perdidos) else "#d62728")
        plt.pause(0.03)


if __name__ == "__main__":
    main()
