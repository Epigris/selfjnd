# SelfJND

SelfJND is a planned open-source Python application that measures an individual's color discrimination ellipses on a personal computer screen, with uncertainty propagation.

<p align="center">
  <img src="docs/images/illustration_ellipse.png" alt="Graph of a session: estimated discrimination ellipse, sampled ellipses and probes" width="600"><br>
  <em>Rendered ellipse and its uncertainties after 101 trials.</em>
</p>

**Status: first prototype (v0).** It infers the three ellipse parameters and keeps all others fixed. This page describes the planned v1. There is no installer yet; to try the prototype from the source code:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -m selfjnd
```

The [`design`](design/) folder contains the working documents, written in French, including the model specification, the interface requirements and the known limitations.

## What about uncharacterized screens?

An error in the assumed primaries, white point or gammas distorts the measured ellipse. SelfJND does not assume that the screen is known exactly:

- **Screen uncertainty is propagated.** Primaries, white point and gammas have prior distributions. The less is known about the screen, the wider the reported uncertainties.
- **Measurements improve the result.** Values from a colorimeter can be entered manually. Without one, the gammas can be estimated within the application.
- **The gamut is enforced.** Colors are chosen within the nominal gamut, with a safety margin. A session is refused if the reference color is too close to its boundary.
- **8-bit rounding is accounted for.** Inference uses the RGB values actually sent to the screen, not the ideal colors requested.

<p align="center">
  <img src="docs/images/illustration_edit.png" alt="Edit window of a screen profile: primaries, white point, gammas and self-calibration buttons" width="700"><br>
  <em>Editing a screen profile.</em>
</p>

This does not remove every source of error. The reported uncertainties are only as good as the priors, and the display's light spectrum is not modeled, so results remain tied to the screen they were measured on. See the [known limitations](design/limites_connues.md) (in French).

## How it works

Discrimination ellipses are measured around a chosen reference color. During a session, the user looks at plates made of colored dots and indicates which of four positions contains a ring-shaped segment of a different color. Luminance noise is added to the dots to make brightness a less useful cue. An adaptive procedure (Psi) picks each new color to be as informative as possible given the previous answers.

<p align="center">
  <img src="docs/images/illustration_plate.png" alt="Plates made of colored dots, with a quarter of a ring in a different color" width="600"><br>
  <em>Example plate with an orange-ish stimulus on a mid-grey reference color.</em>
</p>

Colors are modeled in a MacLeod–Boynton-type chromaticity diagram, derived from the Smith–Pokorny LMS space and adapted to each observer's own isoluminant plane. The three ellipse parameters are inferred with a sequential Monte Carlo algorithm. Uncertainty about the screen and the observer is propagated into the result, but is not itself updated by the answers.

No measuring hardware is required: display gammas, screen resolution, viewing distance and individual isoluminance can be estimated within the application. All calibration parameters can also be entered manually.

Data is stored locally, organized as _screen profile → reference color → user profile → session_. Strictly speaking, results are only comparable when everything upstream in this chain is identical.

<p align="center">
  <img src="docs/images/illustration_interface.png" alt="Main window: list of screens, colors, users and sessions, with the results of the selected session" width="800"><br>
  <em>Main window, with a selected session and its data.</em>
</p>

## Warnings

- SelfJND is not a medical device.
- Sessions involve rapidly changing images and high-contrast patterns.

## License

GNU General Public License, version 3 or later. See [LICENSE](LICENSE).
