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
| Microcontroller | Raspberry Pi Pico 2 W (RP2350) | 3.3 V logic, PIO | |
| Motor | _TBD_ | Rated voltage: _?_ · Gear ratio: _?_ | |
| Encoder | _TBD_ | Type: _quadrature?_ · Counts/rev: _?_ · On motor shaft or output? | |
| Driver | _TBD_ | Max current: _?_ · Inputs: _PWM/DIR or IN1/IN2?_ | |
| Power supply | _TBD_ | Voltage: _?_ · Current: _?_ | |

**Language:** _MicroPython or C/C++ (Pico SDK)?_

## Wiring

| Pico pin | GPIO | Connects to | Purpose |
|:--|:--|:--|:--|
| _?_ | _?_ | Driver PWM / IN1 | Motor speed |
| _?_ | _?_ | Driver DIR / IN2 | Motor direction |
| _?_ | _?_ | Encoder A | Quadrature channel A |
| _?_ | _?_ | Encoder B | Quadrature channel B |
| GND | — | Driver GND **and** supply GND | Common ground |

## Safety rules

- Never power the motor from the Pico's 3.3 V pin. The motor has its own supply.
- The Pico, driver and motor supply must share a **common ground**.
- Check the encoder's output voltage: the Pico's GPIO only accepts **3.3 V**. A 5 V encoder needs a level shifter or divider.

## Checks

- [ ] Pico runs a blink program
- [ ] Motor spins when connected directly to its supply
- [ ] Driver spins the motor from a fixed GPIO signal
- [ ] Encoder channels toggle when I turn the shaft by hand

## Lesson 0 — Why feedback?

Open loop: I choose a PWM and *hope* the motor spins at the speed I want.
Closed loop: I **measure** the speed, compare it with what I want (the **error**), and correct the PWM.

**My answers to the warm-up questions:**

1. _Does 50% PWM always give the same speed?_ →
2. _With `PWM = Kp × error`, what happens when error = 0?_ →
