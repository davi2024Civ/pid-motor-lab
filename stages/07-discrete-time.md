---
title: "Discrete-time details"
parent: Stages
nav_order: 7
---

# Stage 7 — Discrete-time details
{: .no_toc }

**Status:** ⚪ Not started

**Goal:** Make the controller robust as a real digital system.

**What I'll learn:** Fixed loop timing, sample-rate choice, discretization, quantization.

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
_`![step response](../assets/plots/stage7-example.png)`_

## Conclusions

_Did the result match the prediction? Why or why not?_

## Open questions
