"""Descreve a coorte vinculada e interpreta os ajustes ordinais selados."""

import argparse
from contextlib import closing
from pathlib import Path

import joblib
import numpy as np
import polars as pl
from scipy.special import expit

from . import linked_classification as source
from .manual_lyrics import exclusive, meta_get
from .sample_lyrics import stable_readonly

common, data, ordinal = source.common, source.data, source.ordinal
require = common.require
OUTPUT = source.design.ROOT / "reports/interpretacao_9526_v1"
PRIVATE = source.design.ROOT / "data/derived/private_interpretacao_9526_v1"
BASELINE = ["baseline_probability_" + str(i) for i in range(3)]
STEPS = {
    "instrumentalness": 0.10,
    "tempo": 10.0,
    "energy": 0.10,
    "danceability": 0.10,
    "year": 5.0,
}


def checked(path, digest):
    require(common.digest(path) == digest, f"Arquivo diverge do selo: {path.name}.")
    return path


def load_inputs():
    """Lê somente metadados e previsões da coorte de 9.526 faixas."""
    summary_path = source.OUTPUT / "resumo_classificacao.json"
    summary = common.read_json(summary_path)
    require(summary["completed"], "A avaliação ordinal precisa estar concluída.")
    state_path = source.WORKSPACE / "state.sqlite"
    with closing(stable_readonly(state_path)) as db:
        seal = meta_get(db, "seal")
    require(
        common.fingerprint(seal) == summary["signature"] and seal["settings"] == source.SETTINGS,
        "Selo da avaliação ordinal divergente.",
    )
    sample_path = source.sample.WORKSPACE / "amostra_candidata_9526.parquet"
    require(
        seal["sources"][str(sample_path)] == summary["sample_sha256"],
        "Resumo e selo da coorte divergentes.",
    )
    for module in (data, ordinal, ordinal.ordinal, common, source):
        path = Path(module.__file__)
        checked(path, seal["code"][path.name])

    folds_path = source.WORKSPACE / "folds_5x3.parquet"
    prediction_path = source.WORKSPACE / "probabilidades_externas.parquet"
    raw = pl.read_parquet(
        checked(sample_path, summary["sample_sha256"]),
        columns=["track_id", "popularity", "genre", *data.NUMERIC],
    ).sort("track_id")
    folds = pl.read_parquet(checked(folds_path, summary["folds_sha256"])).sort("track_id")
    prediction = pl.read_parquet(
        checked(prediction_path, summary["prediction_sha256"]),
        columns=[*folds.columns[:3], data.TARGET, "observed_class", *BASELINE],
    ).sort("track_id")
    data.audit_folds(folds)
    y = common.categories(raw["popularity"], seal["settings"]["cutpoints"], observed=True)
    require(
        raw.height
        == raw["track_id"].n_unique()
        == summary["sample_tracks"]
        == source.sample.sample.SIZE
        and raw["track_id"].null_count() == 0
        and folds["text_component_id"].n_unique() == summary["components"]
        and raw["track_id"].equals(folds["track_id"])
        and folds.select(folds.columns[:3]).equals(prediction.select(folds.columns[:3]))
        and np.array_equal(raw["popularity"].cast(pl.Float64), prediction[data.TARGET])
        and np.array_equal(y, prediction["observed_class"])
        and np.bincount(y, minlength=3).tolist() == summary["class_counts"],
        "Coorte, divisões, resposta e previsões não coincidem.",
    )
    return raw, folds, prediction, summary, [summary_path, sample_path, folds_path, prediction_path]


def saved_baseline(folds, prediction, summary):
    """Confere os cinco artefatos antes de carregar os modelos locais."""
    parts = source.WORKSPACE / "parts"
    models, sealed_parts, paths = [], {}, []
    for fold in range(5):
        holdout = prediction.filter(pl.col("outer_fold") == fold)
        part = ordinal.read_part(parts, summary["signature"], fold, "baseline", holdout)
        require(part is not None, "Parte ordinal do Baseline ausente.")
        record, probabilities = part
        require(
            np.array_equal(probabilities, holdout.select(BASELINE)),
            "Previsões da parte divergentes.",
        )
        require(
            record["details"]["selected"]["option"] == "none",
            "Baseline com transformação inesperada.",
        )
        stem = parts / f"outer{fold}_baseline"
        model_path = checked(stem.with_suffix(".joblib"), record["model_sha256"])
        models.append(joblib.load(model_path))
        sealed_parts[str(fold)] = record["model_sha256"]
        paths.extend(stem.with_suffix(ext) for ext in (".json", ".joblib", ".parquet"))
    require(len(models) == folds["outer_fold"].n_unique(), "Cobertura dos modelos insuficiente.")
    return models, sealed_parts, paths


def numeric_slopes(preparer, coefficients):
    """Converte coeficientes do Baseline para a escala dos campos originais."""
    columns = preparer["columns"]
    group, _, names = columns.transformers_[0]
    numeric = columns.named_transformers_["metadata_numeric"]
    scale = numeric["scale"].scale_
    weights = coefficients.ravel()[columns.output_indices_["metadata_numeric"]]
    require(
        group == "metadata_numeric"
        and tuple(names) == tuple("model_" + name for name in data.NUMERIC)
        and tuple(numeric.named_steps) == ("impute", "scale")
        and scale.shape == weights.shape == (len(names),)
        and np.isfinite(scale).all()
        and (scale > 0).all()
        and np.isfinite(weights).all(),
        "Escalas ou coeficientes numéricos incompatíveis.",
    )
    return dict(zip(data.NUMERIC, weights / scale, strict=True))


def cumulative_log_odds(probabilities, thresholds):
    ordinal.validate_probabilities(probabilities, len(probabilities))
    require((probabilities > 0).all(), "Previsões seladas saturadas para o contraste.")
    low, mid, high = probabilities.T
    logits = np.column_stack((np.log(mid + high) - np.log(low), np.log(high) - np.log(low + mid)))
    require(
        np.allclose(logits[:, 0] - logits[:, 1], thresholds[1] - thresholds[0], atol=1e-10, rtol=0),
        "Probabilidades incompatíveis com os limiares do ajuste.",
    )
    return logits


def shifted_probabilities(log_odds, shift):
    after = log_odds + shift
    low = expit(-after[:, 0])
    high = expit(after[:, 1])
    return ordinal.validate_probabilities(
        np.column_stack((low, expit(-after[:, 1]) - low, high)), len(after)
    )


def profile(frame):
    rows = []
    for (level,), subset in frame.group_by("observed_class", maintain_order=True):
        for field in data.NUMERIC:
            values = subset["model_" + field].drop_nulls().to_numpy()
            zeros = int(np.sum(values == 0))
            used = values[values > 0] if field == "tempo" else values
            quantiles = np.quantile(used, [0.25, 0.5, 0.75]) if len(used) else (None,) * 3
            rows.append(
                {
                    "classe": level,
                    "atributo": field,
                    "n_classe": subset.height,
                    "n_ausente_invalido": subset.height - len(values),
                    "n_usado": len(used),
                    "n_zero": zeros,
                    "n_ate_001": int(np.sum(values <= 0.01))
                    if field == "instrumentalness"
                    else None,
                    "media": float(np.mean(used)) if len(used) else None,
                    "q25": quantiles[0],
                    "mediana": quantiles[1],
                    "q75": quantiles[2],
                }
            )
    return sorted(rows, key=lambda row: (row["classe"], row["atributo"]))


def genre_profile(frame):
    counts = frame.group_by("model_genre", "observed_class").len()
    totals = dict(frame.group_by("observed_class").len().iter_rows())
    n_by_cell = {(genre, level): n for genre, level, n in counts.iter_rows()}
    rows = []
    for genre in sorted(frame["model_genre"].unique().to_list()):
        by_class = [n_by_cell.get((genre, level), 0) for level in range(3)]
        row = {"genero": genre, "total": sum(by_class)}
        for level, label in enumerate(("baixa", "media", "alta")):
            row[f"n_{label}"] = by_class[level]
            row[f"pct_da_classe_{label}"] = 100 * by_class[level] / totals[level]
        rows.append(row)
    return sorted(rows, key=lambda row: (-row["total"], row["genero"]))


def ordinal_contrasts(frame, prediction, models):
    values = {name: frame["model_" + name].to_numpy() for name in STEPS}
    outer = prediction["outer_fold"].to_numpy()
    baseline = prediction.select(BASELINE).to_numpy()
    odds, contrasts = [], []
    for name, step in STEPS.items():
        x = values[name]
        observed = np.isfinite(x)
        if name == "tempo":
            observed &= x > 0
        require(observed.any(), f"Sem observações válidas para {name}.")
        eligible = observed & (x + step <= x[observed].max() + 1e-12)
        require(eligible.any(), f"Sem suporte marginal para o incremento de {name}.")
        before, after = baseline[eligible].mean(axis=0), np.zeros(3)
        for fold, model in enumerate(models):
            estimator = model["ordinal"]
            slope = numeric_slopes(model["prepare"], estimator.coef_)[name]
            log_odds = cumulative_log_odds(baseline[outer == fold], estimator.thresholds_)
            mask = eligible[outer == fold]
            after += shifted_probabilities(log_odds[mask], step * slope).sum(axis=0)
            odds.append(
                {
                    "atributo": name,
                    "incremento": step,
                    "fold": fold,
                    "coeficiente_por_unidade_original": slope,
                    "razao_chances": float(np.exp(step * slope)),
                }
            )
        after /= eligible.sum()
        for level in range(3):
            contrasts.append(
                {
                    "atributo": name,
                    "incremento": step,
                    "classe": level,
                    "n_comparado": int(eligible.sum()),
                    "n_fora_contraste": len(x) - int(eligible.sum()),
                    "prob_original_pct": 100 * before[level],
                    "prob_com_incremento_pct": 100 * after[level],
                    "variacao_pp": 100 * (after[level] - before[level]),
                }
            )
    return odds, contrasts


def interpret():
    raw, folds, prediction, summary, paths = load_inputs()
    models, sealed_models, part_paths = saved_baseline(folds, prediction, summary)
    # As categorias ausentes na amostra não são usadas na descritiva. As
    # contribuições de todas as categorias permanecem nos logitos já salvos.
    frame, _, _ = data.prepare_metadata(
        raw.with_columns(
            pl.lit(None, dtype=pl.String).alias(c) for c in ("key", "mode", "time_signature")
        )
    )
    require(frame["model_genre"].null_count() == 0, "Gênero ausente na coorte.")
    frame = frame.with_columns(prediction["observed_class"])
    odds, probabilities = ordinal_contrasts(frame, prediction, models)
    seal = {
        "source_signature": summary["signature"],
        "sample_sha256": summary["sample_sha256"],
        "folds_sha256": summary["folds_sha256"],
        "prediction_sha256": summary["prediction_sha256"],
        "baseline_sha256_by_fold": sealed_models,
        "increments": STEPS,
        "code_sha256": common.digest(Path(__file__)),
    }
    with exclusive(PRIVATE / "ordinal"):
        common.prepare_output(OUTPUT, seal, [*paths, *part_paths])
        report = OUTPUT / "resumo_ordinal.json"
        common.atomic_json(report, {**seal, "completed": False})
        tables = {
            "perfil_por_classe.csv": profile(frame),
            "genero_por_classe.csv": genre_profile(frame),
            "razoes_chances_por_fold.csv": odds,
            "contrastes_probabilidades.csv": probabilities,
        }
        for name, rows in tables.items():
            common.write_csv(OUTPUT / name, rows)
        result = {
            **seal,
            "completed": True,
            "n": raw.height,
            "class_counts": summary["class_counts"],
            "components": summary["components"],
            "sha256": {name: common.digest(OUTPUT / name) for name in tables},
        }
        common.atomic_json(report, result)
    return result


def cli(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("etapa", choices=("interpretar", "binaria"))
    args = parser.parse_args(argv)
    if args.etapa == "binaria":
        from .linked_binary_comparison import run

        run()
    else:
        result = interpret()
        print(f"Interpretação concluída para {result['n']} faixas. Saída: {OUTPUT}.", flush=True)
    return 0
