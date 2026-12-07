import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from scipy.sparse import csr_matrix
from src.features.prepare import load_feature_split
from src.features import preprocessing
from src.models import xgboost_model
from src.models import random_forest
from src.models import logistic_regression
from src.models import majority_baseline
from src.models import tune_baselines
from src.models import data

root = Path(__file__).resolve().parents[2]

# Fit separate preprocessors for core and expanded
def prepare_final_data(root):
    root = Path(root)

    train_features, train_targets, train_exclusions = load_feature_split(root, 'train')
    validation_features, validation_targets, validation_exclusions = load_feature_split(root, 'validation')
    test_features, test_targets, test_exclusions = load_feature_split(root, 'test')

    #2020-2023
    development_features = pd.concat([train_features, validation_features], ignore_index=True)

    development_targets = pd.concat([train_targets, validation_targets], ignore_index=True)

    results = {}

    for configuration in ('core', 'expanded'):
        preprocessor = preprocessing.final_make_preprocessor(configuration)

        X_development = csr_matrix(preprocessor.fit_transform(development_features))

        X_test = csr_matrix(preprocessor.transform(test_features))

        results[configuration] = {
            'X_development': X_development,
            'y_development': development_targets.to_numpy(),
            'X_test': X_test,
            'y_test': test_targets.to_numpy(),
            'preprocessor': preprocessor,
            'development_rows': len(development_targets),
            'test_rows': len(test_targets),
            'test_exclusions': test_exclusions
        }
    return results

inputs = prepare_final_data(root)

#Majority Baseline Final Results
models = majority_baseline.fit_final_baselines(inputs)
results = majority_baseline.evaluate_final_baselines(inputs, models)
majority_baseline.save_final_baseline_results(root, inputs, models, results)

#Logistic Regression Final Results
models = logistic_regression.fit_final_logistic_models(inputs, C=1.0, class_weight=None)
results = logistic_regression.evaluate_final_logistic_models(inputs, models)
logistic_regression.save_final_logistic_results(root, inputs, models, results)

#Tuned Baselines Final Results
tuned_inputs = data.load_baseline_inputs(root)
tuned = tune_baselines.tune_baselines(tuned_inputs)
models = tune_baselines.fit_final_tuned_models(inputs, tuned)
results = tune_baselines.evaluate_final_tuned_models(inputs, models)
tune_baselines.save_final_tuning_results(root, inputs, results)

#Random Forest Final Results
models = random_forest.fit_final_random_forest_models(inputs)
results = random_forest.evaluate_final_random_forest_models(inputs, models)
random_forest.save_final_random_forest_results(root, inputs, models, results)

#Tuned Random Forest Final Results
tuned_inputs = data.load_baseline_inputs(root)
rf_tuning = random_forest.tune_random_forest(tuned_inputs)
models = random_forest.fit_final_tuned_random_forest_models(inputs, rf_tuning)
results = random_forest.evaluate_final_tuned_random_forest_models(inputs, models)
random_forest.save_final_random_forest_results(root, inputs, models, results, tuned=True)

#XGBoost Final Results
models = xgboost_model.fit_final_xgboost_models(inputs)
results = xgboost_model.evaluate_final_xgboost_models(inputs, models)
xgboost_model.save_final_xgboost_results(root, inputs, models, results)

#Tuned XGBoost Final Results
tuned_inputs = data.load_baseline_inputs(root)
xgboost_tuning = xgboost_model.tune_xgboost(tuned_inputs)
models = xgboost_model.fit_final_tuned_xgboost_models(inputs, xgboost_tuning)
results = xgboost_model.evaluate_final_tuned_xgboost_models(inputs, models)
xgboost_model.save_final_xgboost_results(root, inputs, models, results, tuned=True)