---
title: "Characterizing the motor (K, τ)"
parent: Stages
nav_order: 3
---

# Stage 3 — Characterizing the motor (K, τ)
{: .no_toc }

**Status:** ⚪ Not started

**Goal:** Apply a PWM step and measure the speed response to find the motor's gain K and time constant τ.

**What I'll learn:** Plant models, first-order systems, transfer functions.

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
_`![step response](../assets/plots/stage3-example.png)`_

## Conclusions

_Did the result match the prediction? Why or why not?_

## Open questions
