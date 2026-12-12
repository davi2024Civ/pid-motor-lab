---
title: Lab log
nav_order: 3
---

# Lab log

Newest entries first. Each entry: date, what I did, what I expected, what happened, next step.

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
