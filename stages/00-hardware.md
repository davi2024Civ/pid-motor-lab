---
title: "Hardware & wiring"
parent: Stages
nav_order: 0
---

# Stage 0 — Hardware & wiring
{: .no_toc }

**Status:** 🟡 In progress

**Goal:** Know exactly what hardware I have, wire it safely, and check that every part works on its own.

## Components

| Part | Model | Key specs | Notes |
|:--|:--|:--|:--|
| Microcontroller | Raspberry Pi Pico 2 W (RP2350) | 3.3 V logic, PIO | Powered by USB while developing |
| Motor | JGA25-370 gearmotor | Rated 6 V · Gear ratio: **to measure** · Speed: **to measure** | Brushed DC motor + gearbox |
| Encoder | Hall-effect encoder on the motor (built in) | Quadrature (A, B) · **1975.3 ± 0.5 counts per output-shaft turn** (measured, see below) | Magnet on the motor shaft, **before** the gearbox |
| Driver | TB6612FNG | Motor supply VM ≤ 13.5 V · Logic VCC 2.7–5.5 V · ~1.2 A continuous per channel | Inputs: PWMA + AIN1/AIN2 + STBY |
| Power supply | 2 × 18650 in series → XL4015 step-down set to 6 V | Battery: 8.4 V full, 7.4 V nominal, ~6 V empty | See the power note below |

<div style="display:flex; flex-wrap:wrap; gap:1.5rem; margin:1rem 0;">
  <figure style="margin:0; flex:1 1 240px; max-width:320px;">
    <img src="../assets/hardware/motor-jga25-370.jpg" alt="JGA25-370 gearmotor with Hall encoder board and six-wire cable">
    <figcaption><strong>Motor:</strong> JGA25-370 gearmotor. The red board at the back is the Hall encoder; the six wires carry motor power, encoder power and the A/B signals.</figcaption>
  </figure>
  <figure style="margin:0; flex:1 1 240px; max-width:320px;">
    <img src="../assets/hardware/xl4015-step-down.jpg" alt="XL4015 step-down converter module with two adjustment trimmers">
    <figcaption><strong>Power:</strong> XL4015 step-down module. The two blue trimmers set the output voltage and the current limit.</figcaption>
  </figure>
</div>

_Photos: seller's product images. To be replaced with photos of my own setup._

**Language:** MicroPython on the Pico, Python on the PC for logging and plots.

### Numbers I will measure myself (not copy from the seller)

- [ ] Encoder counts per **motor** revolution
- [ ] Gear ratio (motor turns per output-shaft turn)
- [x] Encoder counts per **output-shaft** revolution → **1975.3 ± 0.5** ([measurement](#measurement-encoder-counts-per-output-shaft-turn))
- [ ] Speed at full PWM, at 6 V, with no load

## Power — what to watch

```
2×18650 (6.0–8.4 V) ──► XL4015 (set to 6 V) ──► TB6612FNG VM ──► motor
                                                   GND ── common ground ── Pico GND
Pico 3V3(OUT) ──► TB6612FNG VCC and encoder VCC
```

- **Set the XL4015 output to 6 V with a multimeter *before* connecting the driver.**
  The XL4015 also has a current-limit trimmer, which can protect the motor and driver while testing.
- A step-down regulator needs its input to be higher than its output, roughly 1–2 V more under load.
  As the batteries discharge toward ~7 V, the 6 V output will start to sag.
  **Learning point:** the supply voltage changes the motor's speed for the same PWM. That is one of
  the disturbances feedback has to correct.
- Don't discharge 18650 cells below about 3.0 V each (6.0 V for the pack). Use a 2S protection board (BMS)
  or check the voltage regularly.

## Wiring

| Pico physical pin | GPIO | Connects to | Purpose |
|:--|:--|:--|:--|
| 21 | GP16 | Encoder A | Quadrature channel A ✅ wired |
| 22 | GP17 | Encoder B | Quadrature channel B ✅ wired |
| 7 | GP5 | TB6612 PWMB | Motor speed (PWM, 20 kHz) ✅ wired |
| 10 | GP7 | TB6612 BIN1 | Direction ✅ wired |
| 9 | GP6 | TB6612 BIN2 | Direction ✅ wired |
| — | — | TB6612 STBY | Must be HIGH (3.3 V or a GPIO) — _to confirm_ |
| 36 | 3V3(OUT) | TB6612 VCC, encoder VCC | 3.3 V logic supply |
| 38 | GND | TB6612 GND, encoder GND, XL4015 OUT− | **Common ground** |

Other connections: XL4015 OUT+ → TB6612 VM; TB6612 BO1/BO2 → motor terminals (the motor uses **channel B** of the driver).

**Why these pins?**
- Encoder A and B are on **consecutive GPIOs** (GP16, GP17): the firmware reads both in one register access, and a PIO state machine can read them later.
- GP23, GP24, GP25 and GP29 are avoided: on the Pico 2 W they are used by the wireless chip.
- The encoder is powered from **3.3 V**, so its outputs can't exceed 3.3 V and are safe for the Pico.

Check the labels printed on the motor's encoder board to identify each wire (motor +/−, VCC, GND, A, B).
Wire colors are not the same on every motor.

## Safety rules

- Never power the motor from the Pico's 3.3 V pin. The motor has its own supply.
- The Pico, driver and motor supply must share a **common ground**.
- The Pico's GPIO only accepts **3.3 V**. Power the encoder from 3.3 V, or use a level shifter if it needs 5 V.
- Never connect the battery and USB to the Pico's power pins at the same time.

## Checks

- [ ] XL4015 output set to 6 V (measured with a multimeter, no load connected)
- [ ] Pico runs a blink program
- [ ] Motor spins when connected directly to the 6 V output
- [ ] Driver spins the motor in both directions (STBY high, AIN1/AIN2 swapped)
- [x] Encoder channels A and B toggle when I turn the shaft by hand (seen in `tools/visor_tiempo_real.py`)

## Measurement: encoder counts per output-shaft turn

**Date:** 2026-12-14 · **Data:** [`data/calibracion_encoder_20261214_143500.csv`](https://github.com/davi2024Civ/pid-motor-lab/blob/main/data/calibracion_encoder_20261214_143500.csv)
· **Tools:** `firmware/stage00-checks/stream_encoder.py` (Pico, interrupt counting) + `tools/calibrar_pulsos.py` (PC)

**Method.** A mark on the output shaft was aligned with a fixed reference and the count was set to zero.
The shaft was turned by hand, always in the same direction (to avoid gearbox backlash), and the accumulated
count was recorded at the end of each full turn, for 20 turns. Counts are quadrature ×4: every rising and
falling edge of A and B.

![Encoder calibration](../assets/plots/stage0-encoder-calibration.png)

| Quantity | Value |
|:--|:--|
| **Counts per output-shaft turn** (least-squares slope) | **1975.3 ± 0.5** |
| Pulses per channel per output-shaft turn (÷4) | 493.8 ± 0.1 |
| Angular resolution | 0.182° per count |
| Individual turns: mean / standard deviation | 1975.3 / 18.1 counts |
| Intercept of the fit | +16.4 counts |
| Invalid transitions / lost events | 0 / 0 |

**Why the slope, not one turn.** Each click has an alignment error: individual turns scatter by ±18 counts
(std), about ±3° of hand alignment. That error does **not** accumulate, because every record is an absolute
position measured from zero. Fitting a line through all the points averages the click errors, so the slope's
uncertainty (0.5 counts) is about 36 times smaller than the scatter of a single turn.

The ± is the standard error of the slope, computed from the fit residuals $r_i$:

$$
\sigma_m = \sqrt{\frac{\sum r_i^2/(n-2)}{\sum (k_i-\bar k)^2}}
$$

**Note.** This is counts per turn of the **output** shaft = (counts per motor turn) × (gear ratio).
Separating those two numbers needs a different experiment. For controlling the output shaft, this
is the number that matters.

## Lesson 0 — Why feedback?

Open loop: I choose a PWM and *hope* the motor spins at the speed I want.
Closed loop: I **measure** the speed, compare it with what I want (the **error**), and correct the PWM.

**My answers to the warm-up questions:**

1. _Does 50% PWM always give the same speed?_ →
2. _With `PWM = Kp × error`, what happens when error = 0?_ →
