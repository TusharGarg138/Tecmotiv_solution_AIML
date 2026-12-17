import pandas as pd
def test_prediction_output_and_abstention():
    out=pd.read_csv('pred.csv'); assert list(out.columns)==['job_id','p_fail','decision']; assert out.p_fail.between(0,1).all(); assert -1 in set(out.decision)
def test_leakage_columns_are_not_predictors():
    from src.preprocessing import PREDICTORS,LEAKAGE
    assert not set(PREDICTORS)&set(LEAKAGE)

def test_shap_values_are_finite_and_reconstruct_model_output():
    import numpy as np
    import shap
    import joblib
    from src.preprocessing import prepare_frame

    model = joblib.load('models/champion_model.joblib')
    base = model.calibrated_classifiers_[0].estimator
    prep = base.named_steps['prep']
    estimator = base.named_steps['model']
    raw = pd.read_csv('future.csv').head(20)
    frame = prepare_frame(raw)
    matrix = np.asarray(prep.transform(frame))
    explainer = shap.TreeExplainer(estimator, feature_perturbation='tree_path_dependent') if hasattr(estimator,'get_booster') else shap.LinearExplainer(estimator, np.zeros((1, matrix.shape[1])))
    values = np.asarray(explainer.shap_values(matrix)).reshape(matrix.shape)
    assert values.shape == matrix.shape
    assert np.isfinite(values).all()
    reconstructed = np.asarray(explainer.expected_value).reshape(-1)[0] + values.sum(axis=1)
    raw = estimator.predict(matrix, output_margin=True) if hasattr(estimator,'get_booster') else estimator.decision_function(matrix)
    assert np.allclose(reconstructed, raw, atol=1e-4)

def test_explanations_group_one_hot_values_and_show_magnitude():
    import joblib
    from src.explain import explain_pipeline
    from src.preprocessing import prepare_frame

    model = joblib.load('models/champion_model.joblib')
    raw = pd.read_csv('future.csv').iloc[[5]].copy()
    raw['quota_warning'] = 1
    frame = prepare_frame(raw)
    reasons = explain_pipeline(model, frame, top_n=50)
    labels = [reason.split(' (', 1)[0] for reason in reasons]

    assert labels.count('Quota warning') == 1
    assert len(labels) == len(set(labels))
    assert all('SHAP impact of ' in reason for reason in reasons)
