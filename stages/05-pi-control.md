---
title: "PI control & integral windup"
parent: Stages
nav_order: 5
---

# Stage 5 — PI control & integral windup
{: .no_toc }

**Status:** ⚪ Not started

**Goal:** Add the integral term, remove steady-state error, and handle actuator saturation.

**What I'll learn:** Integral action, overshoot, integral windup and anti-windup.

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
_`![step response](../assets/plots/stage5-example.png)`_

## Conclusions

_Did the result match the prediction? Why or why not?_

## Open questions
