"""HTML description of an element, shown in the data panel."""

import math
from html import escape

from selfjnd.model.colorimetry import reference_rgb
from selfjnd.model.parameters import COLOR, SESSION, nominal_values, specs_of
from selfjnd.model.priors import LogNormal
from selfjnd.model.settings import ELLIPSE_NAMES
from selfjnd.ui.formatting import format_additive, format_multiplicative, format_prior
from selfjnd.ui.labels import KIND_LABELS, STATE_LABELS

# Label, conversion factor, unit, and whether the quantity is a positive scale.
REPORTED_LABELS = {
    "semi_minor_axis": ("Semi-minor axis", 1, "", True),
    "semi_major_axis": ("Semi-major axis", 1, "", True),
    "inclination": ("Inclination of the major axis", math.degrees(1), "°", False),
    "s_ellipse": ("Size parameter s", 1, "", False),
    "u_ellipse": ("Shape parameter u", 1, "", False),
    "v_ellipse": ("Shape parameter v", 1, "", False),
}

def _table(rows, header=()):
    head = "".join(f"<th align='left'>{escape(cell)}</th>" for cell in header)
    head = f"<tr>{head}</tr>" if header else ""
    body = "".join(
        "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows
    )
    return f"<table cellpadding='4'>{head}{body}</table>"

def _metadata(element):
    return _table([
        ("Type", KIND_LABELS[element.kind]),
        ("Created", escape(element.created_at.replace("T", " "))),
        ("Modified", escape(element.updated_at.replace("T", " "))),
    ])

def _parameters(database, element):
    priors = database.priors(element.id)
    rows = [
        (escape(spec.label),
         format_prior(priors[spec.name], isinstance(priors[spec.name], LogNormal)),
         spec.unit, spec.level)
        for spec in specs_of(element.kind)
    ]
    return _table(rows, ("Parameter", "Median and 5%–95% range", "Unit", "Level"))

def _swatch(rgb, width):
    color = "#%02x%02x%02x" % tuple(int(value) for value in rgb)
    return (f"<table><tr><td bgcolor='{color}' width='{width}'>"
            "&nbsp;</td></tr></table>")

def _reference_swatch(database, element):
    # The database does not keep the order of the channels.
    return _swatch(reference_rgb(nominal_values(database.priors(element.id))), 160)

def _posterior_row(name, statistics):
    label, factor, unit, is_scale = REPORTED_LABELS[name]
    quantiles = [factor * statistics[key] for key in ("median", "q5", "q95")]
    text = (format_multiplicative if is_scale else format_additive)(*quantiles)
    error = factor * statistics["monte_carlo_variance"]["total"] ** 0.5
    return label, text, unit, f"{error:.1g}"

def _session(database, element):
    trials = database.trials(element.id)
    answered = sum(trial.is_answered for trial in trials)
    posterior = database.posterior(element.id)
    summary = _table([
        ("Trials", str(answered)),
        ("Abandoned trials", str(len(trials) - answered)),
        ("State", f"<b>{STATE_LABELS[database.is_propagated(element.id)]}</b>"),
        ("Trials behind the values below", str(posterior.n_trials)),
    ])
    rows = [_posterior_row(name, posterior.summary[name]) for name in REPORTED_LABELS]
    header = ("Ellipse", "Median and 5%–95% range", "Unit", "Monte Carlo error")
    note = ("<p>Lengths and angles are measured in the individual MacLeod–Boynton "
            "diagram, centered on the reference color.</p>")
    return summary + _table(rows, header) + note

def _trial_result(trial):
    if not trial.is_answered:
        return "Abandoned"
    return "Correct" if trial.is_correct else "Incorrect"

def _trials(database, element):
    """Every probe shown, without the luminance noise of the dots."""
    title = "<h3>Trials</h3>"
    trials = database.trials(element.id)
    if not trials:
        return title + "<p>No trial yet.</p>"
    rows = [
        (str(trial.n), _swatch(trial.rgb, 60), "%d, %d, %d" % trial.rgb,
         _trial_result(trial))
        for trial in trials
    ]
    return title + _table(rows, ("Trial", "Probe", "RGB code", "Answer"))

def _numerical_parameters(database, element):
    settings = database.session_settings(element.id).to_dict()
    priors = settings.pop("ellipse_priors")
    rows = [(name, format_value(value)) for name, value in settings.items()]
    rows += [(f"prior of {name}", format_value(priors[name])) for name in ELLIPSE_NAMES]
    return "<h3>Numerical parameters</h3>" + _table(rows)

def format_value(value):
    if isinstance(value, dict):
        family = value["family"]
        arguments = ", ".join(f"{k} = {v:.6g}" for k, v in value.items() if k != "family")
        return f"{family} ({arguments})"
    return f"{value:g}" if isinstance(value, float) else str(value)

def describe(database, element, with_session_details=False):
    html = _metadata(element)
    if element.kind == SESSION:
        html += _session(database, element)
        if with_session_details:
            html += _trials(database, element)
            html += _numerical_parameters(database, element)
        return html
    if element.kind == COLOR:
        html += _reference_swatch(database, element)
    return html + _parameters(database, element)
