"""
Monte Carlo Simulation for ML Trading Strategies

Implements Monte Carlo methods specifically designed for ML strategies:
1. Model prediction uncertainty
2. Feature perturbation analysis
3. Strategy robustness testing
4. Risk assessment
"""

import numpy as np
import pandas as pd
from typing import Callable, Dict, List, Optional
from dataclasses import dataclass

from src.simulations.monte_carlo import MonteCarloSimulator

# Metrics for which a smaller value is better
ERROR_METRICS = ('mse', 'mae', 'rmse', 'mape')


def _lower_is_better(metric: str) -> bool:
    return metric.lower().split('_')[-1] in ERROR_METRICS


@dataclass
class MonteCarloConfig:
    """Configuration for Monte Carlo simulations."""
    n_simulations: int = 1000
    confidence_level: float = 0.95
    random_seed: int = 42


class MLMonteCarloSimulator:
    """
    Monte Carlo simulator for ML trading strategies.

    Provides:
    - Prediction uncertainty quantification
    - Feature importance via permutation
    - Strategy robustness testing
    - Risk metrics (VaR, CVaR)

    Example:
        >>> simulator = MLMonteCarloSimulator()
        >>> results = simulator.simulate_strategy_returns(model, X, y)
        >>> var_95 = results['var_95']
    """

    def __init__(self, config: Optional[MonteCarloConfig] = None):
        """
        Initialize Monte Carlo simulator.

        Args:
            config: Simulation configuration
        """
        self.config = config or MonteCarloConfig()
        self.rng = np.random.default_rng(self.config.random_seed)
        self.bootstrap = MonteCarloSimulator(
            num_simulations=self.config.n_simulations,
            confidence_level=self.config.confidence_level,
            random_seed=self.config.random_seed
        )

    def simulate_prediction_uncertainty(
        self,
        fit: Callable,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X: np.ndarray,
        n_simulations: Optional[int] = None
    ) -> Dict:
        """
        Estimation uncertainty of predictions for fixed samples.

        The model is refitted on block-bootstrapped training data and every
        refit predicts the same rows of X.

        Args:
            fit: fit(X_train, y_train) returning a model with predict()
            X_train: Training features
            y_train: Training targets
            X: Features to predict on
            n_simulations: Number of refits

        Returns:
            Dictionary with prediction statistics
        """
        indices = self.bootstrap.bootstrap_indices(
            len(X_train), num_paths=n_simulations or self.config.n_simulations
        )
        predictions = np.array(
            [fit(X_train[i], y_train[i]).predict(X) for i in indices]
        )

        return {
            'mean': predictions.mean(axis=0),
            'std': predictions.std(axis=0),
            'lower_95': np.percentile(predictions, 2.5, axis=0),
            'upper_95': np.percentile(predictions, 97.5, axis=0),
            'predictions': predictions
        }

    def feature_permutation_importance(
        self,
        model,
        X: np.ndarray,
        y: np.ndarray,
        feature_names: List[str],
        n_repeats: int = 10
    ) -> pd.DataFrame:
        """
        Calculate feature importance via permutation.

        Args:
            model: Trained model
            X: Test features
            y: Test targets
            feature_names: Names of features
            n_repeats: Number of permutations per feature

        Returns:
            DataFrame with feature importance scores
        """
        # Baseline score
        baseline_score = model.evaluate(X, y)
        metric_name, baseline_metric = list(baseline_score.items())[0]
        # Positive importance always means that permuting made the model worse
        sign = -1.0 if _lower_is_better(metric_name) else 1.0

        importances = []

        for i, feature_name in enumerate(feature_names):
            scores = []

            for _ in range(n_repeats):
                # Permute feature
                X_permuted = X.copy()
                X_permuted[:, i] = self.rng.permutation(X_permuted[:, i])

                # Evaluate with permuted feature
                score = model.evaluate(X_permuted, y)
                metric = list(score.values())[0]
                scores.append(sign * (baseline_metric - metric))

            importances.append({
                'feature': feature_name,
                'importance_mean': np.mean(scores),
                'importance_std': np.std(scores)
            })

        return pd.DataFrame(importances).sort_values('importance_mean', ascending=False)

    def simulate_strategy_returns(
        self,
        model,
        X: np.ndarray,
        y: np.ndarray,
        cost_bps: float = 5.0,
        initial_capital: float = 100000,
        n_simulations: Optional[int] = None
    ) -> Dict:
        """
        Bootstrap the strategy's realised returns net of turnover costs.

        Args:
            model: Model trained on data that precedes X
            X: Out-of-sample features in time order
            y: Return following each row of X
            cost_bps: Cost per unit of turnover, in basis points
            initial_capital: Starting capital
            n_simulations: Number of bootstrap paths

        Returns:
            Dictionary with simulation results and risk metrics
        """
        signals = np.sign(np.asarray(model.predict(X), dtype=float))
        turnover = np.abs(np.diff(signals, prepend=0.0))
        net = signals * np.asarray(y, dtype=float) - turnover * cost_bps / 1e4

        paths = self.bootstrap.bootstrap_returns(
            net, num_paths=n_simulations or self.config.n_simulations
        )
        equity = np.cumprod(1 + paths, axis=1)
        returns = equity[:, -1] - 1
        peaks = np.maximum.accumulate(np.maximum(equity, 1.0), axis=1)
        drawdowns = (equity / peaks - 1).min(axis=1)
        std = paths.std(axis=1, ddof=1)
        sharpe = np.divide(
            paths.mean(axis=1), std, out=np.zeros_like(std), where=std > 0
        ) * np.sqrt(252)

        var_95 = np.percentile(returns, 5)

        return {
            'mean_return': returns.mean(),
            'std_return': returns.std(),
            'median_return': np.median(returns),
            'var_95': var_95,  # Value at Risk (95% confidence)
            'cvar_95': returns[returns <= var_95].mean(),
            'mean_sharpe': sharpe.mean(),
            'mean_max_drawdown': drawdowns.mean(),
            'prob_profit': (returns > 0).mean(),
            'percentile_5': var_95,
            'percentile_95': np.percentile(returns, 95),
            'final_values': initial_capital * equity[:, -1],
            'all_returns': returns,
            'all_sharpe': list(sharpe),
            'all_drawdowns': list(drawdowns)
        }

    def stress_test_features(
        self,
        model,
        X: np.ndarray,
        y: np.ndarray,
        stress_factor: float = 2.0,
        n_simulations: int = 100
    ) -> Dict:
        """
        Stress test model by perturbing features.

        Args:
            model: Trained model
            X: Features
            y: Targets
            stress_factor: Multiplier for feature perturbation
            n_simulations: Number of stress scenarios

        Returns:
            Dictionary with stress test results
        """
        baseline_metrics = model.evaluate(X, y)
        stressed_metrics = []

        for _ in range(n_simulations):
            # Random stress scenario
            perturbation = self.rng.normal(1.0, stress_factor * 0.1, X.shape)
            X_stressed = X * perturbation

            # Evaluate under stress
            metrics = model.evaluate(X_stressed, y)
            stressed_metrics.append(metrics)

        # Aggregate results
        metric_names = list(baseline_metrics.keys())
        results = {'baseline': baseline_metrics}

        for metric in metric_names:
            values = [m[metric] for m in stressed_metrics]
            results[f'{metric}_mean_stressed'] = np.mean(values)
            results[f'{metric}_std_stressed'] = np.std(values)
            results[f'{metric}_worst'] = (
                np.max(values) if _lower_is_better(metric) else np.min(values)
            )

        return results

    def bootstrap_confidence_intervals(
        self,
        model,
        X: np.ndarray,
        y: np.ndarray,
        n_bootstrap: int = 1000,
        confidence: float = 0.95
    ) -> Dict:
        """
        Calculate confidence intervals via bootstrap.

        Args:
            model: Trained model
            X: Features
            y: Targets
            n_bootstrap: Number of bootstrap samples
            confidence: Confidence level

        Returns:
            Dictionary with confidence intervals for each metric
        """
        alpha = 1 - confidence
        lower_percentile = (alpha / 2) * 100
        upper_percentile = (1 - alpha / 2) * 100

        all_metrics = []

        # Stationary bootstrap: errors of a time series are not independent
        for indices in self.bootstrap.bootstrap_indices(len(X), num_paths=n_bootstrap):
            X_boot = X[indices]
            y_boot = y[indices]

            # Evaluate
            metrics = model.evaluate(X_boot, y_boot)
            all_metrics.append(metrics)

        # Calculate confidence intervals
        results = {}
        metric_names = list(all_metrics[0].keys())

        for metric in metric_names:
            values = [m[metric] for m in all_metrics]
            results[f'{metric}_mean'] = np.mean(values)
            results[f'{metric}_lower'] = np.percentile(values, lower_percentile)
            results[f'{metric}_upper'] = np.percentile(values, upper_percentile)

        return results

    def generate_simulation_report(
        self,
        strategy_results: Dict,
        feature_importance: pd.DataFrame = None
    ) -> str:
        """
        Generate comprehensive simulation report.

        Args:
            strategy_results: Results from simulate_strategy_returns
            feature_importance: Feature importance DataFrame

        Returns:
            Formatted report string
        """
        report = []
        report.append("=" * 70)
        report.append("MONTE CARLO SIMULATION REPORT - ML TRADING STRATEGY")
        report.append("=" * 70)
        report.append("")

        # Strategy performance
        report.append("STRATEGY PERFORMANCE METRICS:")
        report.append(f"  Mean Return:           {strategy_results['mean_return']*100:.2f}%")
        report.append(f"  Median Return:         {strategy_results['median_return']*100:.2f}%")
        report.append(f"  Std Return:            {strategy_results['std_return']*100:.2f}%")
        report.append(f"  Mean Sharpe Ratio:     {strategy_results['mean_sharpe']:.2f}")
        report.append("")

        # Risk metrics
        report.append("RISK METRICS:")
        report.append(f"  VaR (95%):             {strategy_results['var_95']*100:.2f}%")
        report.append(f"  CVaR (95%):            {strategy_results['cvar_95']*100:.2f}%")
        report.append(f"  Mean Max Drawdown:     {strategy_results['mean_max_drawdown']*100:.2f}%")
        report.append(f"  Probability of Profit: {strategy_results['prob_profit']*100:.2f}%")
        report.append("")

        # Confidence intervals
        report.append("CONFIDENCE INTERVALS (95%):")
        report.append(f"  5th Percentile:        {strategy_results['percentile_5']*100:.2f}%")
        report.append(f"  95th Percentile:       {strategy_results['percentile_95']*100:.2f}%")
        report.append("")

        # Feature importance
        if feature_importance is not None:
            report.append("TOP 10 IMPORTANT FEATURES:")
            for idx, row in feature_importance.head(10).iterrows():
                report.append(f"  {row['feature']:30s} {row['importance_mean']:8.4f} "
                            f"(±{row['importance_std']:.4f})")
            report.append("")

        report.append("=" * 70)

        return "\n".join(report)


def _fit_forest(X: np.ndarray, y: np.ndarray):
    from src.strategies.ml.models import PricePredictor

    model = PricePredictor(model_type='random_forest', n_estimators=50)
    model.train(X, y)
    return model


def main():
    """Example usage of ML Monte Carlo simulator."""
    print("Monte Carlo Simulation for ML Trading Strategies\n")

    # Generate synthetic data
    np.random.seed(42)
    n_samples = 1000
    n_features = 10

    X = np.random.randn(n_samples, n_features)
    y = X[:, 0] * 0.01 + np.random.randn(n_samples) * 0.02  # Noisy linear relationship

    # Create and train simple model
    from sklearn.ensemble import RandomForestRegressor
    from src.strategies.ml.models import PricePredictor

    model = PricePredictor(model_type='random_forest', n_estimators=50)
    model.train(X[:800], y[:800])

    # Initialize simulator
    simulator = MLMonteCarloSimulator(MonteCarloConfig(n_simulations=500))

    print("1. Simulating prediction uncertainty...")
    uncertainty = simulator.simulate_prediction_uncertainty(
        lambda Xb, yb: _fit_forest(Xb, yb), X[:800], y[:800], X[800:], n_simulations=20
    )
    print(f"   Mean prediction std: {uncertainty['std'].mean():.4f}\n")

    print("2. Calculating feature importance...")
    feature_names = [f"feature_{i}" for i in range(n_features)]
    importance = simulator.feature_permutation_importance(
        model, X[800:], y[800:], feature_names
    )
    print(f"   Top 3 features: {importance['feature'].head(3).tolist()}\n")

    print("3. Simulating strategy returns...")
    results = simulator.simulate_strategy_returns(model, X[800:], y[800:])

    print("\n" + simulator.generate_simulation_report(results, importance))


if __name__ == '__main__':
    main()
