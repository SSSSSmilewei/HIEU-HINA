# Lecture 26 Study Guide: Application — AI for Global Nuclear Monitoring

> This page is a study guide written by the HINA Association, not official lecture notes; for the official content, refer to the slides and recordings.

## What This Lecture Covers

A guest application lecture: how AI monitors nuclear tests worldwide, against the backdrop of the Comprehensive Nuclear-Test-Ban Treaty (CTBT): 170 seismic stations listen around the clock, 90% of the tens of thousands of daily detections are noise, and low-yield tests slip through. The speaker writes the entire monitoring pipeline as a Bayesian generative model: NET-VISA models the detections, SIG-VISA models complete seismograms; events, propagation, detection, and noise all become probability models (in a probabilistic programming language), and inference runs backward from signals to events — a scaled-up version of this course's Bayes nets. It is in daily use at the treaty organization, with recall on low-magnitude events 20%–100% higher than the human one; it located North Korea's 2013 test. The moral is plain: to do better, improve the model or add sensors.

## Why It Comes Here

The course's knowledge assembled into one machine: Bayesian inference, latent variables, sensor models, and decisions (a "report" trades misses against false alarms) all in one real system.

## Key Takeaways

- Monitoring nuclear tests = inferring "what happened, where and when" from noise-laced signals.
- The Bayesian recipe: write P(signals|events) P(events), invert for P(events|signals).
- NET-VISA models detections; SIG-VISA models full waveforms and is more sensitive.
- Probabilistic programming turns geophysics into inspectable, composable models.
- Non-detections are evidence too: silent stations also constrain the event's location and magnitude.
- Inference searches for the most likely explanation (MAP), running faster than real time on a laptop.
- Models are never perfect, human review remains necessary, and flagging is a decision with thresholds.

## How to Study It

Watch the official slides and recording linked on the entry (this guest lecture has only the official source). Listen for two things: why the problem is hard, and how a better model buys recall; skim the generative-model code for the gist.
