import numpy as np
import shap


FRIENDLY = {
    'tenant_id': 'Tenant',
    'quota_warning': 'Quota warning',
    'concurrent_jobs': 'Number of active jobs for this tenant',
    'queue_depth': 'System queue depth',
    'dest_latency_ms': 'Destination latency',
    'size_mb': 'File size',
    'file_type': 'File type',
    'hour_of_day': 'Start hour',
    'day_of_week': 'Day of week',
    'protocol': 'Transfer protocol',
    'source': 'Submission source',
    'region': 'Destination region',
    'chunk_size_mb': 'Transfer chunk size',
    'queue_per_concurrency': 'Queue depth per active job',
}

DERIVED_GROUPS = {
    'hour_sin': 'hour_of_day',
    'hour_cos': 'hour_of_day',
    'dow_sin': 'day_of_week',
    'dow_cos': 'day_of_week',
    'log_size_mb': 'size_mb',
    'latency_log': 'dest_latency_ms',
}


def underlying_pipeline(model):
    if hasattr(model, 'calibrated_classifiers_'):
        return model.calibrated_classifiers_[0].estimator
    return model


def transformed_and_shap(model, frame):
    base = underlying_pipeline(model)
    prep = base.named_steps['prep']
    estimator = base.named_steps['model']
    matrix = np.asarray(prep.transform(frame), dtype=float)
    names = list(prep.get_feature_names_out())

    if not hasattr(estimator, 'coef_') and not hasattr(estimator, 'get_booster'):
        return matrix, names, None

    background = getattr(model, 'shap_background_', None)
    if background is None:
        background = np.zeros((1, matrix.shape[1]), dtype=float)
    else:
        background = np.asarray(background, dtype=float)
    if hasattr(estimator, 'get_booster'):
        explainer = shap.TreeExplainer(estimator, feature_perturbation='tree_path_dependent')
        contributions = np.asarray(explainer.shap_values(matrix), dtype=float)
    else:
        explainer = shap.LinearExplainer(estimator, background)
        contributions = np.asarray(explainer.shap_values(matrix), dtype=float)
    if contributions.ndim == 3:
        contributions = contributions[:, :, 1] if contributions.shape[-1] > 1 else contributions[:, :, 0]
    contributions = np.asarray(contributions).reshape(matrix.shape)
    return matrix, names, contributions


def calibrated_feature_contributions(model, matrix, contributions):
    base = underlying_pipeline(model)
    estimator = base.named_steps['model']
    if not hasattr(estimator, 'decision_function'):
        return contributions, False
    raw_scores = np.asarray(estimator.decision_function(matrix), dtype=float).reshape(-1)

    calibrated = getattr(model, 'calibrated_classifiers_', None)
    if not calibrated:
        return contributions, False

    calibrator = calibrated[0].calibrators[0]
    if not hasattr(calibrator, 'predict'):
        return contributions, False

    epsilon = 1e-5
    plus = np.asarray(calibrator.predict(raw_scores + epsilon), dtype=float).reshape(-1)
    minus = np.asarray(calibrator.predict(raw_scores - epsilon), dtype=float).reshape(-1)
    probability_derivatives = (plus - minus) / (2 * epsilon)
    return contributions * probability_derivatives[:, None], True


def _feature_group(raw_name, frame):
    raw = raw_name.replace('cat__', '').replace('num__', '')
    if raw in DERIVED_GROUPS:
        return DERIVED_GROUPS[raw]
    return next(
        (
            column
            for column in sorted(frame.columns, key=len, reverse=True)
            if raw == column or raw.startswith(column + '_')
        ),
        raw,
    )


def _display_feature(key, frame, row_index):
    label = FRIENDLY.get(key, key.replace('_', ' '))
    if key in frame.columns:
        shown = str(frame.iloc[row_index][key])
    else:
        shown = 'the submitted value'
    return label, shown


def explain_pipeline(model, frame, top_n=3, by_row=False):
    matrix, names, contributions = transformed_and_shap(model, frame)
    if contributions is None:
        return [
            ['The selected model does not expose additive per-feature contributions.'] * top_n
            for _ in range(len(frame))
        ]
    if len(frame):
        contributions, calibrated = calibrated_feature_contributions(
            model,
            matrix,
            contributions,
        )
    else:
        calibrated = False

    feature_groups = [_feature_group(name, frame) for name in names]
    explanations = []
    for row_index, row_contributions in enumerate(contributions):
        grouped = {}
        for key, contribution in zip(feature_groups, row_contributions):
            grouped[key] = grouped.get(key, 0.0) + float(contribution)
        order = sorted(grouped, key=lambda key: abs(grouped[key]), reverse=True)[:top_n]
        reasons = []
        for key in order:
            contribution = grouped[key]
            label, shown = _display_feature(key, frame, row_index)
            direction = 'raises' if contribution >= 0 else 'lowers'
            if calibrated:
                impact = f'{contribution * 100:+.2f} percentage points (local approximation)'
            else:
                impact = f'{contribution:+.3f} model-score units'
            reasons.append(
                f'{label} ({shown}) has a SHAP impact of {impact} and {direction} '
                'the failure risk.'
            )
        explanations.append(reasons)

    if len(frame) == 1 and not by_row:
        return explanations[0]
    return explanations
