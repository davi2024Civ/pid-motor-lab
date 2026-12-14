---
title: Lab log
nav_order: 3
---

# Lab log

Newest entries first. Each entry: date, what I did, what I expected, what happened, next step.

---

## 2026-12-14 — Encoder calibrated: 1975.3 counts per output-shaft turn

- **Did:** Built a continuous encoder viewer (Pico interrupts + PC real-time plot) and a calibration tool.
  Turned the output shaft by hand 20 times, recording the accumulated count after each turn.
- **Result:** **1975.3 ± 0.5 counts per output-shaft turn** (least-squares slope), 0.182° per count.
  Individual turns scatter by ±18 counts because of hand alignment, but the fit averages that out.
  Details in [Stage 0](stages/00-hardware#measurement-encoder-counts-per-output-shaft-turn).
- **Learned:** sampling vs. interrupts (the sampled viewer had gaps; interrupts catch every edge),
  quadrature ×4 counting, and why a regression over many turns beats a single-turn measurement.
- **Changed:** the encoder is wired to GP16/GP17, so the driver pins move to GP14, GP15, GP18, GP19.
- **Next:** wire the driver and finish the Stage 0 checks.

---

## 2026-12-12 — Hardware chosen

- **Motor:** JGA25-370 gearmotor, 6 V, with a built-in Hall quadrature encoder.
- **Driver:** TB6612FNG.
- **Power:** 2 × 18650 in series → XL4015 step-down set to 6 V.
- **Decided:** I will **measure** the speed, gear ratio and encoder counts myself instead of
  trusting the seller's numbers.
- **Noticed:** the step-down can't hold 6 V when the batteries are low, so the motor's speed for a given
  PWM will change as the batteries discharge. That is a disturbance feedback should correct.
- **Next:** wire it up following [Stage 0](stages/00-hardware) and complete the checks.

---

## 2026-12-12 — Project start

- **Did:** Defined the learning roadmap (stages 0–8) and set up this site.
- **Decided:** Start with **speed control**, because motor speed behaves like a first-order system
  and makes each PID term easier to understand. Position control comes later (stage 6).
- **Questions to think about:**
  1. With 50% PWM and no feedback, will the motor always spin at the same speed? What could change it?
  2. If the controller is `PWM = Kp × error` and the motor reaches the setpoint exactly, the error is zero,
     so the PWM is zero. What happens next?
- **Next:** Fill in the hardware details in [Stage 0](stages/00-hardware).
