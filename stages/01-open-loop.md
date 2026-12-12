---
title: "Open loop: PWM drive"
parent: Stages
nav_order: 1
---

# Stage 1 — Open loop: PWM drive
{: .no_toc }

**Status:** ⚪ Not started

**Goal:** Spin the motor in both directions at different PWM duty cycles, with no feedback.

**What I'll learn:** PWM, direction control, the dead zone (minimum PWM to start moving), nonlinearity.

## Theory

_Notes in my own words. Math works here: inline $\tau$, or display:_

$$
u(t) = K_p\,e(t) + K_i \int_0^t e(\tau)\,d\tau + K_d \frac{de(t)}{dt}
$$

## Prediction

_Written **before** running the experiment._

## Experiment

_Setup, code version (commit), parameters._

## Results

_Plots go in `assets/plots/` and are embedded like this:_
_`![step response](../assets/plots/stage1-example.png)`_

## Conclusions

_Did the result match the prediction? Why or why not?_

## Open questions
