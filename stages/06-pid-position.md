---
title: "PID & position control"
parent: Stages
nav_order: 6
---

# Stage 6 — PID & position control
{: .no_toc }

**Status:** ⚪ Not started

**Goal:** Control the shaft position with a full PID.

**What I'll learn:** Derivative action, noise sensitivity, derivative filtering, why position is harder than speed.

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
_`![step response](../assets/plots/stage6-example.png)`_

## Conclusions

_Did the result match the prediction? Why or why not?_

## Open questions
