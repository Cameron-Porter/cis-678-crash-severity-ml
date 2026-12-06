import json
from pathlib import Path

import pandas as pd

from src.data.preprocess import sha256
from src.models.logistic_regression import fit_logistic_models, evaluate_logistic_models, save_logistic_results, fit_final_logistic_models, evaluate_final_logistic_models, save_final_logistic_results
from src.models.majority_baseline import fit_baselines, evaluate_baselines, fit_final_baselines, evaluate_final_baselines, save_final_baseline_results

C_VALUES = (0.01, 0.1, 1.0, 10.0, 100.0)
CLASS_WEIGHTS = (None, 'balanced')
SELECTION_RULE = 'Highest validation macro-F1; exact ties use smaller C, then unweighted, then core.'


def rank_candidates(metrics):
    return metrics.sort_values(['macro_f1', 'C', 'class_weight', 'configuration'],
                               ascending=[False, True, False, True], kind='stable')


def tune_baselines(inputs):
    candidates, per_class, confusion = [], [], []
    best_models, best_results, best_metrics = {}, {}, {}
    for C in C_VALUES:
        for weight in CLASS_WEIGHTS:
            models = fit_logistic_models(inputs, C=C, class_weight=weight)
            results = evaluate_logistic_models(inputs, models)
            for configuration, result in results.items():
                settings = dict(C=C, class_weight=weight or 'unweighted', configuration=configuration)
                metrics = result['metrics'] | settings
                candidates.append(metrics)
                per_class.append(result['per_class'].assign(**settings))
                confusion.append(result['confusion'].assign(**settings))
                previous = best_metrics.get(configuration)
                if previous is None or rank_candidates(pd.DataFrame([metrics, previous])).iloc[0].to_dict() == metrics:
                    best_metrics[configuration] = metrics
                    best_models[configuration] = models[configuration]
                    best_results[configuration] = result | {'metrics': metrics}
    ranked = rank_candidates(pd.DataFrame(candidates)).reset_index(drop=True)
    selected = pd.DataFrame(best_metrics.values())
    majority = evaluate_baselines(inputs, fit_baselines(inputs))
    comparison = pd.concat([
        pd.DataFrame([r['metrics'] for r in majority.values()]).assign(model='majority'),
        selected.assign(model='tuned_logistic_regression'),
    ], ignore_index=True)
    return dict(candidates=ranked, per_class=pd.concat(per_class, ignore_index=True),
                confusion=pd.concat(confusion, ignore_index=True), models=best_models,
                results=best_results, winner=ranked.iloc[0].to_dict(), comparison=comparison)

def fit_final_tuned_models(inputs, tuning):
    models = {}
    for configuration, result in tuning['results'].items():
        metrics = result['metrics']
        C = float(metrics['C'])
        weight = metrics['class_weight']
        if weight == 'unweighted':
            weight = None
        fitted = fit_final_logistic_models({configuration: inputs[configuration]},C=C,class_weight=weight)
        models[configuration] = fitted[configuration]
    return models

def evaluate_final_tuned_models(inputs, models):
    results = {}

    for configuration, model in models.items():
        evaluated = evaluate_final_logistic_models({configuration: inputs[configuration]}, {configuration: model})
        result = evaluated[configuration]
        parameters = model.get_params()
        result['metrics'].update(C=parameters['C'], class_weight=parameters['class_weight'] or 'unweighted', model_id='tuned_logistic_regression')
        results[configuration] = result

    majority_models = fit_final_baselines(inputs)
    majority = evaluate_final_baselines(inputs, majority_models)
    for configuration, result in majority.items():
        result['metrics']['model_id'] = 'majority'
    comparison = pd.concat([pd.DataFrame([r['metrics'] for r in majority.values()]), pd.DataFrame([r['metrics'] for r in results.values()])], ignore_index=True)
    return dict(
        models=models,
        results=results,
        majority_models=majority_models,
        majority_results=majority,
        comparison=comparison
    )


def save_tuning_results(root, inputs, tuning):
    root = Path(root)
    save_logistic_results(root, inputs, tuning['models'], tuning['results'], tuned=True)
    report = root / 'results/baseline_tuning'
    for name in ('candidates', 'per_class', 'confusion', 'comparison'):
        filename = f'candidate_{name}.csv' if name in ('per_class', 'confusion') else f'{name}.csv'
        tuning[name].to_csv(report / filename, index=False, lineterminator='\n')
    path = report / 'run.json'
    run = json.loads(path.read_text(encoding='utf8'))
    run['search'] = dict(C=list(C_VALUES), class_weight=list(CLASS_WEIGHTS), selection_rule=SELECTION_RULE,
                         winner=tuning['winner'], refit_on_validation=False)
    for relative in ('src/models/tune_baselines.py', 'src/models/majority_baseline.py'):
        run['source_hashes'][relative] = sha256(root / relative)
    path.write_text(json.dumps(run, indent=2, sort_keys=True)+'\n', encoding='utf8')

def save_final_tuning_results(root, inputs, final):
    root = Path(root)
    save_final_logistic_results(root, inputs, final['models'], final['results'])
    save_final_baseline_results(root, inputs, final['majority_models'], final['majority_results'])
    report = root / 'results/baseline_tuning/final_test'
    report.mkdir(parents=True, exist_ok=True)
    final['comparison'].to_csv(report / 'comparison.csv', index=False, lineterminator='\n')

    run = {
        'fit_years': [2020, 2021, 2022, 2023],
        'evaluation_year': 2024,
        'selection_rule': SELECTION_RULE,
        'selected_models': {
            configuration: {
                'C': float(result['metrics']['C']),
                'class_weight': result['metrics']['class_weight']
            }
            for configuration, result in final['results'].items()
        }
    }

    (report / 'run.json').write_text(
        json.dumps(run, indent=2, sort_keys=True) + '\n',
        encoding='utf8'
    )