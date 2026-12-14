"""calibrar_pulsos.py — Medir cuántas cuentas da el encoder por cada vuelta del eje de salida.

Usa el mismo programa del Pico que el visor: firmware/stage00-checks/stream_encoder.py
guardado como main.py.

Procedimiento:
  1. Pon una marca en el eje (cinta, rueda, plumón) y una referencia fija al lado.
  2. Alinea la marca con la referencia y pulsa "Poner en 0".
  3. Gira el eje UNA vuelta completa, SIEMPRE en el mismo sentido, hasta que la
     marca vuelva a la referencia, y pulsa "Registrar vuelta" (o la barra espaciadora).
  4. Repite hasta 100 vueltas. Cada registro guarda las cuentas ACUMULADAS desde el 0.
  5. La pendiente de la recta "cuentas vs. vueltas" es el número de cuentas por vuelta.

Uso (con Thonny cerrado):
    py tools/calibrar_pulsos.py            # busca el Pico automáticamente
    py tools/calibrar_pulsos.py COM5       # puerto indicado a mano
    py tools/calibrar_pulsos.py --demo     # sin Pico: eje simulado girando solo

Teclas: espacio = registrar vuelta · u = deshacer · r = poner en 0 · g = guardar CSV
"""

import csv
import datetime
import math
import os
import sys
import time

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import Button

from visor_tiempo_real import FuenteSerial, buscar_pico

MAX_VUELTAS = 100

# Matplotlib usa "r" (vista inicial) y "g" (cuadrícula) como atajos: los liberamos
plt.rcParams["keymap.home"] = [k for k in plt.rcParams["keymap.home"] if k != "r"]
plt.rcParams["keymap.grid"] = [k for k in plt.rcParams["keymap.grid"] if k != "g"]
CARPETA_DATOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


class FuenteDemoCalibracion:
    """Eje simulado que gira solo a velocidad constante.
    Las cuentas por vuelta simuladas NO son las de tu motor: solo sirven para probar."""
    CUENTAS_POR_VUELTA_SIM = 1000.0
    VUELTAS_POR_SEGUNDO = 0.5

    def __init__(self):
        self.t0 = time.perf_counter()

    def leer(self):
        t = time.perf_counter() - self.t0
        pos = int(t * self.VUELTAS_POR_SEGUNDO * self.CUENTAS_POR_VUELTA_SIM)
        return [f"E 0 {pos} 0 0 0"]


class Calibrador:
    def __init__(self):
        self.pos_pico = None     # posición que reporta el Pico (contada por interrupciones)
        self.cero = 0            # posición del Pico al pulsar "Poner en 0"
        self.registros = []      # cuentas acumuladas al terminar la vuelta 1, 2, 3, ...
        self.invalidas = 0
        self.perdidos = 0
        self.archivo = None

    # --- datos del Pico ---------------------------------------------------
    def procesar(self, linea):
        partes = linea.split()
        if len(partes) < 6 or partes[0] != "E":
            return
        try:
            self.pos_pico = int(partes[2])
            self.invalidas = int(partes[3])
            self.perdidos = int(partes[4])
        except ValueError:
            pass

    @property
    def cuentas(self):
        """Cuentas desde el último 'Poner en 0'."""
        return 0 if self.pos_pico is None else self.pos_pico - self.cero

    # --- acciones ---------------------------------------------------------
    def poner_en_cero(self):
        self.cero = self.pos_pico or 0
        self.registros = []
        self.archivo = None

    def registrar(self):
        if len(self.registros) < MAX_VUELTAS and self.pos_pico is not None:
            self.registros.append(self.cuentas)
            self.guardar()

    def deshacer(self):
        if self.registros:
            self.registros.pop()
            self.guardar()

    # --- análisis ---------------------------------------------------------
    def ajuste(self):
        """Recta por mínimos cuadrados: cuentas = m · vuelta + b, incluyendo el punto (0, 0).
        Devuelve (m, b, incertidumbre de m) o None si hay pocos datos."""
        n = len(self.registros)
        if n < 2:
            return None
        k = np.arange(0, n + 1, dtype=float)                 # vueltas: 0, 1, ..., n
        c = np.array([0] + self.registros, dtype=float)      # cuentas acumuladas
        m, b = np.polyfit(k, c, 1)
        residuos = c - (m * k + b)
        s2 = residuos @ residuos / (len(k) - 2) if len(k) > 2 else 0.0
        sigma_m = math.sqrt(s2 / np.sum((k - k.mean()) ** 2))
        return m, b, sigma_m

    def incrementos(self):
        """Cuentas de cada vuelta individual (diferencia entre registros consecutivos)."""
        return np.diff([0] + self.registros)

    def guardar(self):
        os.makedirs(CARPETA_DATOS, exist_ok=True)
        if self.archivo is None:
            sello = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            self.archivo = os.path.join(CARPETA_DATOS, f"calibracion_encoder_{sello}.csv")
        with open(self.archivo, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["vuelta", "cuentas_acumuladas", "cuentas_en_esta_vuelta"])
            w.writerow([0, 0, ""])
            for i, (acum, inc) in enumerate(zip(self.registros, self.incrementos()), start=1):
                w.writerow([i, acum, inc])
        return self.archivo


def main():
    args = sys.argv[1:]
    if "--demo" in args:
        fuente, nombre = FuenteDemoCalibracion(), "simulación"
    else:
        puerto = args[0] if args else buscar_pico()
        if puerto is None:
            sys.exit("No encontré el Pico. Conéctalo, cierra Thonny, o indica el puerto: "
                     "py tools/calibrar_pulsos.py COM5")
        fuente, nombre = FuenteSerial(puerto), puerto

    cal = Calibrador()

    plt.ion()
    fig = plt.figure(figsize=(12, 7.5))
    fig.canvas.manager.set_window_title(f"Calibración del encoder — {nombre}")
    ax_acum = fig.add_axes([0.07, 0.20, 0.50, 0.50])
    ax_inc = fig.add_axes([0.65, 0.20, 0.32, 0.50])

    texto_grande = fig.text(0.02, 0.965, "", fontsize=22, weight="bold", va="top")
    texto_info = fig.text(0.02, 0.885, "", fontsize=11, family="monospace", va="top")
    texto_estado = fig.text(0.98, 0.885, "", fontsize=10, ha="right", va="top")

    # Botones
    b_cero = Button(fig.add_axes([0.07, 0.04, 0.16, 0.07]), "Poner en 0  (r)")
    b_reg = Button(fig.add_axes([0.25, 0.04, 0.24, 0.07]), "Registrar vuelta  (espacio)",
                   color="#c8e6c9", hovercolor="#a5d6a7")
    b_undo = Button(fig.add_axes([0.51, 0.04, 0.14, 0.07]), "Deshacer  (u)")
    b_save = Button(fig.add_axes([0.67, 0.04, 0.16, 0.07]), "Guardar CSV  (g)")

    mensaje = {"txt": "Alinea la marca y pulsa «Poner en 0»."}

    def accion_cero(_=None):
        cal.poner_en_cero()
        mensaje["txt"] = "En 0. Gira UNA vuelta completa y pulsa «Registrar vuelta»."

    def accion_registrar(_=None):
        if len(cal.registros) >= MAX_VUELTAS:
            mensaje["txt"] = f"Ya tienes {MAX_VUELTAS} vueltas. Guarda o pon en 0 para empezar otra vez."
            return
        cal.registrar()
        mensaje["txt"] = f"Vuelta {len(cal.registros)} registrada: {cal.registros[-1]:+d} cuentas acumuladas."

    def accion_deshacer(_=None):
        cal.deshacer()
        mensaje["txt"] = "Último registro borrado."

    def accion_guardar(_=None):
        if cal.registros:
            mensaje["txt"] = "Guardado en " + os.path.relpath(cal.guardar())
        else:
            mensaje["txt"] = "No hay vueltas registradas todavía."

    b_cero.on_clicked(accion_cero)
    b_reg.on_clicked(accion_registrar)
    b_undo.on_clicked(accion_deshacer)
    b_save.on_clicked(accion_guardar)

    def tecla(ev):
        {" ": accion_registrar, "u": accion_deshacer,
         "r": accion_cero, "g": accion_guardar}.get(ev.key, lambda: None)()

    fig.canvas.mpl_connect("key_press_event", tecla)

    while plt.fignum_exists(fig.number):
        for linea in fuente.leer():
            cal.procesar(linea)

        n = len(cal.registros)
        texto_grande.set_text(f"Cuentas desde 0: {cal.cuentas:+d}     Vueltas registradas: {n}/{MAX_VUELTAS}")

        # --- gráfica de cuentas acumuladas y recta ajustada ---
        ax_acum.clear()
        k = np.arange(0, n + 1)
        c = np.array([0] + cal.registros)
        ax_acum.plot(k, c, "o", color="#1f77b4", ms=5, label="registros")
        r = cal.ajuste()
        if r:
            m, b, sm = r
            ax_acum.plot(k, m * k + b, "-", color="#d62728", lw=1.2, label="ajuste lineal")
        ax_acum.set_xlabel("vueltas")
        ax_acum.set_ylabel("cuentas acumuladas")
        ax_acum.set_title("Cuentas vs. vueltas (la pendiente = cuentas por vuelta)")
        ax_acum.grid(True, alpha=0.3)
        if n:
            ax_acum.legend(loc="upper left")

        # --- gráfica de cuentas en cada vuelta ---
        ax_inc.clear()
        inc = cal.incrementos()
        if n:
            ax_inc.bar(np.arange(1, n + 1), inc, color="#90caf9", width=0.8)
            ax_inc.axhline(np.mean(inc), color="#d62728", lw=1, label=f"promedio {np.mean(inc):.1f}")
            span = max(5, (inc.max() - inc.min()) * 0.6)
            ax_inc.set_ylim(inc.min() - span, inc.max() + span)
            ax_inc.legend(loc="upper right", fontsize=9)
        ax_inc.set_xlabel("número de vuelta")
        ax_inc.set_title("Cuentas en cada vuelta")
        ax_inc.grid(True, axis="y", alpha=0.3)

        # --- resultados ---
        if r:
            m, b, sm = r
            inc_std = np.std(inc, ddof=1) if n > 1 else 0
            texto_info.set_text(
                f"Cuentas por vuelta (pendiente): {abs(m):.2f} ± {sm:.2f}      "
                f"pulsos por canal (÷4): {abs(m) / 4:.2f}\n"
                f"Cada vuelta por separado: promedio {np.mean(inc):.1f}, desviación {inc_std:.1f} cuentas      "
                f"ordenada b = {b:+.1f}\n"
                f"{mensaje['txt']}"
            )
        else:
            texto_info.set_text("Registra al menos 2 vueltas para calcular la pendiente.\n\n" + mensaje["txt"])

        alerta = cal.invalidas or cal.perdidos
        texto_estado.set_text(f"inválidas: {cal.invalidas}   perdidos: {cal.perdidos}")
        texto_estado.set_color("#d62728" if alerta else "gray")

        plt.pause(0.05)


if __name__ == "__main__":
    main()
