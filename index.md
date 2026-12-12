---
title: Home
layout: home
nav_order: 1
---

# PID Motor Lab

I'm learning **control theory** by building a PID controller for a DC motor with an encoder,
running on a **Raspberry Pi Pico 2 W**. The goal is not just a motor that holds its speed —
it's to *understand* why each piece of the controller exists.

## Method

1. **Predict** what will happen before every experiment, and write it down.
2. **Measure**: log data from the Pico over serial and plot it on the PC.
3. **Compare** the prediction with the measurement. Surprises are where the learning is.
4. **Conclude** in my own words.

## Roadmap

| Stage | Topic | Status |
|:--|:--|:--|
| 0 | [Hardware & wiring](stages/00-hardware) | 🟡 In progress |
| 1 | [Open loop: PWM drive](stages/01-open-loop) | ⚪ Not started |
| 2 | [Measuring: encoder, position & speed](stages/02-encoder) | ⚪ Not started |
| 3 | [Characterizing the motor (K, τ)](stages/03-system-id) | ⚪ Not started |
| 4 | [P control of speed](stages/04-p-control) | ⚪ Not started |
| 5 | [PI control & integral windup](stages/05-pi-control) | ⚪ Not started |
| 6 | [PID & position control](stages/06-pid-position) | ⚪ Not started |
| 7 | [Discrete-time details](stages/07-discrete-time) | ⚪ Not started |
| 8 | [Model-based tuning & feedforward](stages/08-model-based) | ⚪ Not started |

Status legend: ⚪ not started · 🟡 in progress · 🟢 done

## The loop we're building

```
setpoint ──►(+)──► error ──► [Controller] ──► PWM ──► [Motor] ──► speed
             ▲(−)                                                  │
             └──────────────── [Encoder] ◄─────────────────────────┘
```

See the [Lab log](log) for the day-by-day record.
