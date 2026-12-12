---
title: "P control of speed"
parent: Stages
nav_order: 4
---

# Stage 4 — P control of speed
{: .no_toc }

**Status:** ⚪ Not started

**Goal:** Close the loop with a proportional controller and observe steady-state error.

**What I'll learn:** Feedback, loop gain, why a P controller alone can't reach zero error.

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
_`![step response](../assets/plots/stage4-example.png)`_

## Conclusions

_Did the result match the prediction? Why or why not?_

## Open questions
