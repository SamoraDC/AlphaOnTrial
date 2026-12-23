"""Scalers, selectors and validation splits must only learn from training data."""

import numpy as np
import pandas as pd
import pytest

from src.data.features import FeatureEngine
from src.strategies.ml.examples.monte_carlo_ml import MLMonteCarloSimulator, MonteCarloConfig
from src.strategies.ml.features.feature_engineering import FeatureEngineer
from src.strategies.ml.models import PricePredictor, TrendClassifier
from src.strategies.ml.validation.cross_validator import CrossValidator
from src.strategies.ml.validation.model_validator import ModelValidator
from tests.causal_utils import CUT, make_ohlcv, perturb_future


def test_scaler_for_a_fold_ignores_later_rows() -> None:
    data = make_ohlcv()
    fitted = []
    for frame in (data, data.iloc[: CUT + 1]):
        fe = FeatureEngineer()
        features = fe.engineer_features(frame)
        X, _ = fe.prepare_ml_dataset(features, scale_features=True, train_size=100)
        fitted.append((fe.scaler.mean_.copy(), fe.scaler.scale_.copy(), X[:100]))
    for full, truncated in zip(*fitted):
        np.testing.assert_allclose(full, truncated)


def test_scaling_without_a_training_boundary_is_refused() -> None:
    fe = FeatureEngineer()
    features = fe.engineer_features(make_ohlcv())
    with pytest.raises(ValueError):
        fe.prepare_ml_dataset(features, scale_features=True)


def test_prepare_dataset_does_not_leak_labels_into_caller_frame() -> None:
    fe = FeatureEngineer()
    features = fe.engineer_features(make_ohlcv())
    fe.prepare_ml_dataset(features, scale_features=False)
    assert "next_return" not in features.columns


def test_feature_selection_for_a_fold_ignores_later_rows() -> None:
    engine = FeatureEngine()
    full = engine.create_features(make_ohlcv())
    other = engine.create_features(perturb_future(make_ohlcv()))
    pick = lambda df: engine.select_features(df, train_end=40, top_k=8)
    assert pick(full) == pick(other) == pick(full.iloc[:40])


def test_feature_selection_uses_forward_returns() -> None:
    rng = np.random.default_rng(1)
    returns = rng.normal(0, 0.01, 500)
    frame = pd.DataFrame(
        {
            "returns": returns,
            "log_returns": np.log1p(returns),
            "leading": np.r_[returns[1:], 0.0] + rng.normal(0, 0.002, 500),
        }
    )
    picked = FeatureEngine().select_features(frame, train_end=400, top_k=1)
    assert picked == ["leading"]


@pytest.mark.parametrize("horizon", [1, 5])
@pytest.mark.parametrize("embargo", [0, 3])
def test_purged_split_removes_overlapping_labels(horizon: int, embargo: int) -> None:
    cv = CrossValidator(n_splits=4)
    folds = list(cv.purged_cross_validation(203, label_horizon=horizon,
                                            embargo_size=embargo))
    assert len(folds) == 4
    tested = np.concatenate([test for _, test in folds])
    np.testing.assert_array_equal(tested, np.arange(203))
    for train, test in folds:
        start, end = test[0], test[-1]
        before, after = train[train < start], train[train > end]
        assert np.all(before + horizon < start)
        assert np.all(after > end + horizon + embargo)
        if len(before):
            assert before.max() == start - horizon - 1


@pytest.mark.parametrize("split", ["time_series", "rolling"])
def test_walk_forward_cv_leaves_a_label_gap(split: str) -> None:
    cv = CrossValidator(n_splits=4)
    if split == "time_series":
        folds = cv.time_series_split(300, label_horizon=5)
    else:
        folds = cv.rolling_window_split(300, 100, label_horizon=5)
    for train, test in folds:
        assert train.max() + 5 < test.min()


def test_model_validator_purges_the_train_boundary() -> None:
    X = np.arange(300, dtype=float).reshape(-1, 1)
    X_train, X_test, _, _ = ModelValidator().train_test_split(X, X[:, 0], label_horizon=5)
    assert X_train.max() + 5 < X_test.min()


def test_small_positive_returns_are_not_read_as_class_labels() -> None:
    clf = TrendClassifier(model_type="logistic", neutral_threshold=0.001)
    returns = np.linspace(0.0005, 0.02, 60)
    labels = clf.to_labels(returns)
    assert set(labels) == {1, 2}


def test_gradient_boosting_has_no_fake_confidence_interval() -> None:
    model = PricePredictor(model_type="gradient_boosting", n_estimators=5)
    X = np.random.default_rng(0).normal(size=(40, 3))
    model.train(X, X[:, 0])
    with pytest.raises(NotImplementedError):
        model.predict_with_confidence(X)


class _LinearModel:
    def fit_data(self, X: np.ndarray, y: np.ndarray) -> "_LinearModel":
        self.coef = np.linalg.lstsq(X, y, rcond=None)[0]
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return X @ self.coef

    def evaluate(self, X: np.ndarray, y: np.ndarray) -> dict:
        return {"test_mse": float(np.mean((y - self.predict(X)) ** 2))}


def _linear_problem() -> tuple:
    X = np.random.default_rng(0).normal(size=(200, 3))
    y = X[:, 0] * 2.0 + np.random.default_rng(1).normal(0, 0.1, 200)
    return X, y


def test_permutation_importance_ranks_the_informative_feature_first() -> None:
    X, y = _linear_problem()
    sim = MLMonteCarloSimulator(MonteCarloConfig(n_simulations=20))
    table = sim.feature_permutation_importance(
        _LinearModel().fit_data(X, y), X, y, ["signal", "noise1", "noise2"]
    )
    assert table.iloc[0]["feature"] == "signal"
    assert table.iloc[0]["importance_mean"] > 0


def test_prediction_uncertainty_is_about_the_same_sample() -> None:
    X, y = _linear_problem()
    sim = MLMonteCarloSimulator(MonteCarloConfig(n_simulations=30))
    out = sim.simulate_prediction_uncertainty(
        lambda Xb, yb: _LinearModel().fit_data(Xb, yb), X[:150], y[:150], X[150:]
    )
    point = _LinearModel().fit_data(X[:150], y[:150]).predict(X[150:])
    np.testing.assert_allclose(out["mean"], point, atol=0.1)
    assert out["std"].max() < 0.2


def test_example_backtests_only_out_of_sample_rows_with_costs() -> None:
    from src.strategies.ml.examples.ml_strategy_example import MLTradingStrategy

    strategy = MLTradingStrategy("X", model_type="random_forest")
    strategy.load_data(df=make_ohlcv())
    strategy.engineer_features()
    strategy.prepare_datasets()
    signals = strategy.generate_signals(n_splits=3, min_train_size=150)
    assert signals.index.min() >= strategy.features.index[150]
    free = strategy.backtest(signals, cost_bps=0.0, periods_per_year=252)
    costly = strategy.backtest(signals, cost_bps=50.0, periods_per_year=252)
    assert costly["total_return"] < free["total_return"]
    assert np.isfinite(costly["sharpe_ratio"])
