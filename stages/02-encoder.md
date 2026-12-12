---
title: "Measuring: encoder, position & speed"
parent: Stages
nav_order: 2
---

# Stage 2 — Measuring: encoder, position & speed
{: .no_toc }

**Status:** ⚪ Not started

**Goal:** Read the quadrature encoder and compute position (counts, degrees) and speed (RPM).

**What I'll learn:** Quadrature decoding, counts per revolution, gear ratio, sampling time, measurement noise.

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
_`![step response](../assets/plots/stage2-example.png)`_

## Conclusions

_Did the result match the prediction? Why or why not?_

## Open questions
