"""Compara logística binária e ordinal nas divisões agrupadas já seladas."""

import warnings
from functools import partial
from importlib.metadata import version
from pathlib import Path

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from threadpoolctl import threadpool_limits

from . import linked_interpretation as interpretation
from .manual_lyrics import exclusive

common, data = interpretation.common, interpretation.data
ordinal, source, require = interpretation.ordinal, interpretation.source, interpretation.require
PRIVATE = interpretation.PRIVATE / "binaria"
OUTPUT = interpretation.OUTPUT.with_name("comparacao_binaria_9526_v1")
ALPHAS = tuple(source.SETTINGS["alphas"])
CUTS = (40, 20)


def fit_binary(x, target, alpha):
    require(set(target) == {0, 1}, "O treino binário exige as duas classes.")
    # O objetivo médio do LBFGS usa L2 de intensidade 1/(C * n).
    model = LogisticRegression(
        C=1 / (len(target) * alpha), solver="lbfgs", max_iter=1000, tol=1e-7, random_state=42
    )
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        model.fit(x, target)
    require(np.array_equal(model.classes_, [0, 1]), "Classes binárias inesperadas.")
    return model


def fit_part(frame, target, outer_train, inner):
    """Seleciona L2 pela perda logarítmica interna reunida e refaz no treino externo."""
    require(
        np.array_equal(inner == -1, ~outer_train) and set(inner[outer_train]) == {0, 1, 2},
        "Divisão interna inválida.",
    )
    trial = np.full((len(ALPHAS), len(target)), np.nan)
    for k in range(3):
        validation = inner == k
        train = outer_train & ~validation
        require(set(target[validation]) == {0, 1}, "Classe ausente na parte interna de validação.")
        prep = ordinal.preprocessor("baseline", "none")
        train_x = prep.fit_transform(frame.filter(train))
        validation_x = prep.transform(frame.filter(validation))
        for index, alpha in enumerate(ALPHAS):
            model = fit_binary(train_x, target[train], alpha)
            trial[index, validation] = model.predict_proba(validation_x)[:, 1]
    require(np.isfinite(trial[:, outer_train]).all(), "Cobertura interna incompleta.")
    losses = [log_loss(target[outer_train], p[outer_train], labels=[0, 1]) for p in trial]
    best = min(losses)
    alpha = max(
        alpha
        for alpha, loss in zip(ALPHAS, losses, strict=True)
        if loss - best <= source.SETTINGS["tie_tolerance"]
    )
    prep = ordinal.preprocessor("baseline", "none")
    model = fit_binary(prep.fit_transform(frame.filter(outer_train)), target[outer_train], alpha)
    probabilities = model.predict_proba(prep.transform(frame.filter(~outer_train)))[:, 1]
    slopes = interpretation.numeric_slopes(prep, model.coef_)
    return {
        "alpha": alpha,
        "inner_log_loss": {str(a): float(loss) for a, loss in zip(ALPHAS, losses, strict=True)},
        "probability": probabilities.tolist(),
        "odds_ratios": {
            name: float(np.exp(increment * slopes[name]))
            for name, increment in interpretation.STEPS.items()
        },
    }


def checkpoint(path, identity, calculate):
    if path.exists():
        record = common.read_json(path)
        require(
            record["identity"] == identity
            and record["result_sha256"] == common.fingerprint(record["result"]),
            f"Parte binária incompatível ou corrompida: {path.name}.",
        )
        return record["result"]
    result = calculate()
    common.atomic_json(
        path,
        {"identity": identity, "result_sha256": common.fingerprint(result), "result": result},
    )
    return result


def metrics(target, p):
    require(
        len(target) == len(p)
        and np.isfinite(p).all()
        and ((p >= 0) & (p <= 1)).all()
        and set(target) == {0, 1},
        "Probabilidades binárias ou classes de avaliação inválidas.",
    )
    return {
        "n": len(p),
        "positivas": int(target.sum()),
        "log_loss": float(log_loss(target, p, labels=[0, 1])),
        "brier": float(brier_score_loss(target, p)),
        "average_precision": float(average_precision_score(target, p)),
        "auc_roc": float(roc_auc_score(target, p)),
    }


def evaluate(frame, folds, prediction, signature):
    scores, odds, selected = [], [], []
    outer = folds["outer_fold"].to_numpy()
    observed = prediction.select(interpretation.BASELINE).to_numpy()
    for cut in CUTS:
        target = (prediction[data.TARGET].to_numpy() >= cut).astype(int)
        reference = observed[:, 2] if cut == 40 else observed[:, 1:].sum(axis=1)
        binary = np.full(len(target), np.nan)
        for fold in range(5):
            train = outer != fold
            part = checkpoint(
                PRIVATE / f"corte{cut}_fold{fold}.json",
                {"selo": signature, "corte": cut, "fold": fold},
                partial(fit_part, frame, target, train, folds[f"inner_outer_{fold}"].to_numpy()),
            )
            binary[~train] = part["probability"]
            for name, increment in interpretation.STEPS.items():
                odds.append(
                    {
                        "corte": cut,
                        "fold": fold,
                        "atributo": name,
                        "incremento": increment,
                        "razao_chances": part["odds_ratios"][name],
                    }
                )
            for alpha, loss in part["inner_log_loss"].items():
                selected.append(
                    {
                        "corte": cut,
                        "fold": fold,
                        "alpha": float(alpha),
                        "log_loss_interna": loss,
                        "selecionado": float(alpha) == part["alpha"],
                    }
                )
            print(f"Corte {cut}, parte externa {fold + 1}/5 conferida.", flush=True)
        # As duas alternativas usam exatamente os mesmos desfechos e faixas.
        for fold in (-1, *range(5)):
            mask = np.ones(len(target), dtype=bool) if fold == -1 else outer == fold
            for model, probabilities in (("ordinal", reference), ("binaria", binary)):
                scores.append(
                    {
                        "corte": cut,
                        "fold": fold,
                        "modelo": model,
                        **metrics(target[mask], probabilities[mask]),
                    }
                )
    return {
        "metricas_binarias.csv": scores,
        "razoes_chances_binarias.csv": odds,
        "selecoes_binarias.csv": selected,
    }


def run():
    raw, folds, prediction, summary, inputs = interpretation.load_inputs()
    models, sealed_models, parts = interpretation.saved_baseline(folds, prediction, summary)
    print("Verificando o catálogo selado e recuperando os preditores categóricos.", flush=True)
    sample, sample_summary, catalog_inputs = source.load_sample()
    require(
        sample.select(raw.columns).equals(raw)
        and sample_summary["private_sample_sha256"] == summary["sample_sha256"],
        "Covariáveis e coorte seladas divergem.",
    )
    frame, _, _ = data.prepare_metadata(sample)
    frame = frame.select(data.BASELINE)
    seal = {
        "source_signature": summary["signature"],
        "folds_sha256": summary["folds_sha256"],
        "sample_sha256": summary["sample_sha256"],
        "prediction_sha256": summary["prediction_sha256"],
        "baseline_sha256_by_fold": sealed_models,
        "cuts": CUTS,
        "alphas": ALPHAS,
        "increments": interpretation.STEPS,
        "code": {p.name: common.digest(p) for p in (Path(__file__), Path(interpretation.__file__))},
        "runtime": {name: version(name) for name in ("scikit-learn", "numpy", "scipy", "polars")},
    }
    with exclusive(PRIVATE), threadpool_limits(limits=2):
        for i, model in enumerate(models):
            mask = folds["outer_fold"] == i
            require(
                np.allclose(
                    model.predict_proba(frame.filter(mask)),
                    prediction.filter(mask).select(interpretation.BASELINE).to_numpy(),
                    rtol=0,
                    atol=1e-10,
                ),
                "O Baseline recarregado não reproduz as probabilidades externas seladas.",
            )
        for path in (PRIVATE, OUTPUT):
            common.prepare_output(path, seal, [*inputs, *parts, *catalog_inputs])
        report = OUTPUT / "resumo_binaria.json"
        common.atomic_json(report, {**seal, "completed": False})
        tables = evaluate(frame, folds, prediction, common.fingerprint(seal))
        for name, rows in tables.items():
            common.write_csv(OUTPUT / name, rows)
        common.atomic_json(
            report,
            {
                **seal,
                "completed": True,
                "n": len(prediction),
                "external_parts": 10,
                "sha256": {name: common.digest(OUTPUT / name) for name in tables},
            },
        )
    print(f"Comparação binária concluída. Saída: {report}.", flush=True)
