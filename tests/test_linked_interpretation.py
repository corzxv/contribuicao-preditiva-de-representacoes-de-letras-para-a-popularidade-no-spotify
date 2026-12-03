"""Verifica probabilidades ajustadas e retomada da comparação binária em dados sintéticos."""

import numpy as np
import polars as pl
import pytest
from threadpoolctl import threadpool_limits

from tcc_music_popularity import linked_binary_comparison as binary
from tcc_music_popularity import linked_interpretation as interpretation


def fixture():
    rng = np.random.default_rng(42)
    ids = np.arange(90)
    y = ids // 15 % 3
    frame = pl.DataFrame(
        {
            **{
                "model_" + name: 3 * rng.normal(size=len(ids)) + 10
                for name in interpretation.data.NUMERIC
            },
            **{
                "model_" + name: [str(i % 3) for i in ids]
                for name in interpretation.data.CATEGORICAL
            },
        }
    )
    return frame, ids, y


def test_odds_shift_matches_full_ordinal_prediction():
    frame, _, target = fixture()
    prep = interpretation.ordinal.preprocessor("baseline", "none")
    model = interpretation.ordinal.ordinal.OrdinalLogit(alpha=0.1).fit(
        prep.fit_transform(frame), target
    )
    predicted = model.predict_proba(prep.transform(frame))
    odds = interpretation.cumulative_log_odds(predicted, model.thresholds_)
    slope = interpretation.numeric_slopes(prep, model.coef_)["tempo"]
    changed = frame.with_columns(pl.col("model_tempo") + 10)
    np.testing.assert_allclose(
        interpretation.shifted_probabilities(odds, slope * 10),
        model.predict_proba(prep.transform(changed)),
        atol=1e-12,
        rtol=0,
    )
    with pytest.raises(ValueError, match="limiares"):
        interpretation.cumulative_log_odds(predicted, model.thresholds_ + [0, 1])


def test_binary_reuses_saved_parts_and_compares_same_cohort(tmp_path, monkeypatch):
    frame, ids, y = fixture()
    outer = ids % 5
    folds = pl.DataFrame(
        {
            "outer_fold": outer,
            **{f"inner_outer_{i}": np.where(outer == i, -1, ids // 5 % 3) for i in range(5)},
        }
    )
    prediction = pl.DataFrame(
        {
            interpretation.data.TARGET: np.array([10.0, 25.0, 50.0])[y],
            **{name: np.full(len(y), 1 / 3) for name in interpretation.BASELINE},
        }
    )
    monkeypatch.setattr(binary, "PRIVATE", tmp_path)
    with threadpool_limits(limits=1):
        result = binary.evaluate(frame, folds, prediction, "fixture")
    assert len(list(tmp_path.glob("*.json"))) == 10
    overall = [row for row in result["metricas_binarias.csv"] if row["fold"] == -1]
    assert [(row["corte"], row["positivas"], row["n"]) for row in overall] == [
        (40, 30, 90),
        (40, 30, 90),
        (20, 60, 90),
        (20, 60, 90),
    ]
    assert sum(r["selecionado"] for r in result["selecoes_binarias.csv"]) == 10

    def fail_on_fit(*args, **kwargs):
        raise AssertionError("A retomada deve usar o checkpoint.")

    monkeypatch.setattr(binary, "fit_part", fail_on_fit)
    assert binary.evaluate(frame, folds, prediction, "fixture") == result
    with pytest.raises(ValueError, match="incompatível"):
        binary.evaluate(frame, folds, prediction, "outro-selo")
