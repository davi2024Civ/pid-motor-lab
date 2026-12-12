---
title: "Model-based tuning & feedforward"
parent: Stages
nav_order: 8
---

# Stage 8 — Model-based tuning & feedforward
{: .no_toc }

**Status:** ⚪ Not started

**Goal:** Use the Stage 3 model to calculate gains instead of guessing, and add feedforward.

**What I'll learn:** Pole placement, feedforward, comparing theory to reality.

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
_`![step response](../assets/plots/stage8-example.png)`_

## Conclusions

_Did the result match the prediction? Why or why not?_

## Open questions
