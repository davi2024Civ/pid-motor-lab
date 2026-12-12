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
| Encoder | Hall-effect encoder on the motor (built in) | Quadrature (A, B) · Counts/rev: **to measure** | Magnet on the motor shaft, **before** the gearbox |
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

**Language:** _MicroPython or C/C++ (Pico SDK)?_

### Numbers I will measure myself (not copy from the seller)

- [ ] Encoder counts per **motor** revolution
- [ ] Gear ratio (motor turns per output-shaft turn)
- [ ] Encoder counts per **output-shaft** revolution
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
| 21 | GP16 | TB6612 PWMA | Motor speed (PWM) |
| 22 | GP17 | TB6612 AIN1 | Direction |
| 24 | GP18 | TB6612 AIN2 | Direction |
| 25 | GP19 | TB6612 STBY | Enable the driver (HIGH = on) |
| 19 | GP14 | Encoder A | Quadrature channel A |
| 20 | GP15 | Encoder B | Quadrature channel B |
| 36 | 3V3(OUT) | TB6612 VCC, encoder VCC | 3.3 V logic supply |
| 38 | GND | TB6612 GND, encoder GND, XL4015 OUT− | **Common ground** |

Other connections: XL4015 OUT+ → TB6612 VM; TB6612 AO1/AO2 → motor terminals.

**Why these pins?**
- Encoder A and B are on **consecutive GPIOs** (GP14, GP15), so they can later be read by a PIO state machine.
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
- [ ] Encoder channels A and B toggle when I turn the shaft by hand

## Lesson 0 — Why feedback?

Open loop: I choose a PWM and *hope* the motor spins at the speed I want.
Closed loop: I **measure** the speed, compare it with what I want (the **error**), and correct the PWM.

**My answers to the warm-up questions:**

1. _Does 50% PWM always give the same speed?_ →
2. _With `PWM = Kp × error`, what happens when error = 0?_ →
