"""
Monte Carlo Simulation for risk analysis and strategy validation
"""

from typing import Dict, Any, List, Optional, Callable
import pandas as pd
import numpy as np
from loguru import logger


class MonteCarloSimulator:
    """
    Monte Carlo simulation framework for risk analysis and strategy validation

    Uses random sampling to simulate multiple possible outcomes and assess
    strategy performance under different market conditions.
    """

    def __init__(
        self,
        num_simulations: int = 1000,
        confidence_level: float = 0.95,
        random_seed: Optional[int] = None
    ):
        """
        Initialize Monte Carlo simulator

        Args:
            num_simulations: Number of simulation runs
            confidence_level: Confidence level for VaR/CVaR (default: 0.95)
            random_seed: Random seed for reproducibility
        """
        self.num_simulations = num_simulations
        self.confidence_level = confidence_level

        # Private generator: global NumPy state neither affects nor is affected
        self.rng = np.random.default_rng(random_seed)

        self.simulation_results: List[Dict[str, Any]] = []

        logger.info(
            f"MonteCarloSimulator initialized: {num_simulations} simulations, "
            f"confidence={confidence_level}"
        )

    def simulate_price_paths(
        self,
        initial_price: float,
        num_days: int,
        mu: float,
        sigma: float,
        num_paths: Optional[int] = None
    ) -> np.ndarray:
        """
        Simulate price paths using Geometric Brownian Motion

        Args:
            initial_price: Starting price
            num_days: Number of days to simulate
            mu: Expected return (drift)
            sigma: Volatility (standard deviation)
            num_paths: Number of paths (defaults to num_simulations)

        Returns:
            Array of simulated price paths [num_paths, num_days]
        """
        if num_paths is None:
            num_paths = self.num_simulations

        dt = 1/252  # Daily time step

        # Generate random returns
        random_returns = self.rng.normal(
            (mu - 0.5 * sigma**2) * dt,
            sigma * np.sqrt(dt),
            size=(num_paths, num_days)
        )

        # Calculate price paths
        price_paths = np.zeros((num_paths, num_days + 1))
        price_paths[:, 0] = initial_price

        for t in range(1, num_days + 1):
            price_paths[:, t] = price_paths[:, t-1] * np.exp(random_returns[:, t-1])

        logger.info(f"Generated {num_paths} price paths for {num_days} days")
        return price_paths

    def bootstrap_indices(
        self,
        n_obs: int,
        method: str = 'stationary',
        block_size: Optional[int] = None,
        num_paths: Optional[int] = None
    ) -> np.ndarray:
        """
        Row indices for dependent-data bootstraps, shape [num_paths, n_obs]

        'stationary' is Politis and Romano (1994): blocks have geometric length
        with mean ``block_size``. 'block' uses fixed-length blocks. Both wrap
        around the sample so that every observation is equally likely.
        """
        if n_obs < 2:
            raise ValueError("At least two observations are required")
        if method not in ('stationary', 'block'):
            raise ValueError(f"Unknown bootstrap method: {method}")
        paths = self.num_simulations if num_paths is None else num_paths
        length = block_size or max(1, round(n_obs ** (1 / 3)))

        starts = self.rng.integers(0, n_obs, size=(paths, n_obs))
        if method == 'stationary':
            new_block = self.rng.random((paths, n_obs)) < 1.0 / length
        else:
            new_block = np.zeros((paths, n_obs), dtype=bool)
            new_block[:, ::length] = True
        new_block[:, 0] = True

        position = np.arange(n_obs)
        block_begin = np.maximum.accumulate(np.where(new_block, position, 0), axis=1)
        first = np.take_along_axis(starts, block_begin, axis=1)
        return (first + position - block_begin) % n_obs

    def bootstrap_returns(
        self,
        returns: np.ndarray,
        method: str = 'stationary',
        block_size: Optional[int] = None,
        num_paths: Optional[int] = None
    ) -> np.ndarray:
        """
        Resample returns of shape [T] or [T, assets]

        Whole rows are drawn, which keeps the cross-correlation between assets;
        drawing blocks keeps short-range autocorrelation.

        Returns:
            Array of shape [num_paths, T] or [num_paths, T, assets]
        """
        values = np.asarray(returns, dtype=float)
        if not np.isfinite(values).all():
            raise ValueError("returns must not contain NaN or infinite values")
        indices = self.bootstrap_indices(len(values), method, block_size, num_paths)
        return values[indices]

    def simulate_strategy(
        self,
        returns: np.ndarray,
        initial_capital: float = 100000.0,
        method: str = 'stationary',
        block_size: Optional[int] = None,
        strategy_fn: Optional[Callable[[np.ndarray], np.ndarray]] = None,
        periods_per_year: int = 252
    ) -> Dict[str, Any]:
        """
        Sampling uncertainty of a strategy's performance

        Args:
            returns: Without ``strategy_fn``, the strategy's own per-period
                returns net of costs. With it, market returns [T] or [T, assets].
            initial_capital: Starting capital
            method: 'stationary' or 'block'
            block_size: (Mean) block length, default T**(1/3)
            strategy_fn: Maps one resampled market path to net strategy returns.
                It must itself be free of look-ahead.
            periods_per_year: Used to annualise the Sharpe ratio

        Returns:
            Dictionary with simulation results and statistics. The intervals do
            not correct for having selected the strategy on the same data.
        """
        results = []
        for i, path in enumerate(self.bootstrap_returns(returns, method, block_size)):
            net = strategy_fn(path) if strategy_fn else path
            net = np.asarray(net, dtype=float)
            if net.ndim != 1:
                raise ValueError("strategy returns must be one-dimensional")
            equity = np.cumprod(1 + net)
            peak = np.maximum.accumulate(np.maximum(equity, 1.0))
            std = net.std(ddof=1)
            results.append({
                'simulation_id': i,
                'final_equity': initial_capital * equity[-1],
                'total_return': equity[-1] - 1,
                'sharpe_ratio': net.mean() / std * np.sqrt(periods_per_year) if std > 0 else 0.0,
                'max_drawdown_pct': float((1 - equity / peak).max() * 100),
            })

        self.simulation_results = results
        stats = self._calculate_statistics(results, initial_capital)

        logger.info(
            f"Simulation complete: Expected return={stats['expected_return']:.2%}, "
            f"VaR={stats['var_95']:.2%}, CVaR={stats['cvar_95']:.2%}"
        )

        return stats

    def _rebuild_bars(self, data: pd.DataFrame, indices: np.ndarray) -> pd.DataFrame:
        """
        Synthetic OHLCV from resampled bars expressed relative to the prior close

        Resampling price levels would splice unrelated levels together and
        inflate volatility many times over, so returns are resampled instead.
        """
        previous = data['close'].shift(1)
        prices = [c for c in ('open', 'high', 'low', 'close') if c in data.columns]
        ratios = data[prices].div(previous, axis=0).iloc[1:]

        synthetic = data.copy()
        closes = data['close'].iloc[0] * np.cumprod(ratios['close'].to_numpy()[indices])
        base = np.r_[data['close'].iloc[0], closes[:-1]]
        for column in prices:
            values = base * ratios[column].to_numpy()[indices]
            synthetic.iloc[1:, synthetic.columns.get_loc(column)] = values
        for column in synthetic.columns.difference(prices):
            synthetic.iloc[1:, synthetic.columns.get_loc(column)] = (
                data[column].iloc[1:].to_numpy()[indices]
            )
        return synthetic

    def _bootstrap_resample(self, data: pd.DataFrame) -> pd.DataFrame:
        """One synthetic price history from the stationary bootstrap"""
        indices = self.bootstrap_indices(len(data) - 1, 'stationary', num_paths=1)[0]
        return self._rebuild_bars(data, indices)

    def _block_bootstrap_resample(
        self,
        data: pd.DataFrame,
        block_size: Optional[int] = None
    ) -> pd.DataFrame:
        """One synthetic price history from the fixed-block bootstrap"""
        indices = self.bootstrap_indices(len(data) - 1, 'block', block_size, 1)[0]
        return self._rebuild_bars(data, indices)

    def _parametric_resample(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Gaussian i.i.d. returns with the sample mean and volatility

        Ignores fat tails and volatility clustering; prefer the bootstraps.
        """
        returns = data['close'].pct_change().dropna()
        synthetic_returns = np.r_[
            0.0, self.rng.normal(returns.mean(), returns.std(), size=len(data) - 1)
        ]

        synthetic_data = data.copy()
        synthetic_data['close'] = data['close'].iloc[0] * (1 + synthetic_returns).cumprod()

        # Adjust OHL proportionally
        price_ratio = synthetic_data['close'] / data['close']
        for column in ('open', 'high', 'low'):
            synthetic_data[column] = data[column] * price_ratio

        return synthetic_data

    def _calculate_statistics(
        self,
        results: List[Dict[str, Any]],
        initial_capital: float
    ) -> Dict[str, Any]:
        """
        Calculate statistical metrics from simulation results

        Args:
            results: List of simulation results
            initial_capital: Starting capital

        Returns:
            Dictionary with statistical metrics
        """
        returns = [r['total_return'] for r in results]
        final_equities = [r['final_equity'] for r in results]
        sharpe_ratios = [r['sharpe_ratio'] for r in results]
        max_drawdowns = [r['max_drawdown_pct'] for r in results]

        # Value at Risk (VaR) and Conditional Value at Risk (CVaR)
        alpha = 1 - self.confidence_level
        var_95 = np.quantile(returns, alpha, method='lower')
        cvar_95 = np.mean([r for r in returns if r <= var_95])

        # Probability of profit
        prob_profit = sum(1 for r in returns if r > 0) / len(returns)

        # Percentiles
        percentiles = {
            '5th': np.percentile(returns, 5),
            '25th': np.percentile(returns, 25),
            '50th': np.percentile(returns, 50),
            '75th': np.percentile(returns, 75),
            '95th': np.percentile(returns, 95),
        }

        return {
            'num_simulations': len(results),
            'initial_capital': initial_capital,

            # Return statistics
            'expected_return': np.mean(returns),
            'median_return': np.median(returns),
            'std_return': np.std(returns),
            'min_return': min(returns),
            'max_return': max(returns),

            # Risk metrics
            'var_95': var_95,
            'cvar_95': cvar_95,
            'prob_profit': prob_profit,

            # Final equity statistics
            'expected_final_equity': np.mean(final_equities),
            'median_final_equity': np.median(final_equities),
            'min_final_equity': min(final_equities),
            'max_final_equity': max(final_equities),

            # Performance metrics
            'avg_sharpe_ratio': np.mean(sharpe_ratios),
            'avg_max_drawdown': np.mean(max_drawdowns),

            # Percentiles
            'percentiles': percentiles,

            # Raw results
            'all_results': results,
        }

    def plot_results(
        self,
        save_path: Optional[str] = None,
        show_plot: bool = True
    ) -> None:
        """
        Plot Monte Carlo simulation results

        Args:
            save_path: Path to save plot (optional)
            show_plot: Whether to display plot
        """
        if not self.simulation_results:
            logger.warning("No simulation results to plot")
            return

        import matplotlib.pyplot as plt

        returns = [r['total_return'] for r in self.simulation_results]

        fig, axes = plt.subplots(2, 2, figsize=(15, 10))

        # 1. Histogram of returns
        axes[0, 0].hist(returns, bins=50, edgecolor='black', alpha=0.7)
        axes[0, 0].axvline(np.mean(returns), color='red', linestyle='--',
                          label=f'Mean: {np.mean(returns):.2%}')
        axes[0, 0].axvline(np.median(returns), color='green', linestyle='--',
                          label=f'Median: {np.median(returns):.2%}')
        axes[0, 0].set_xlabel('Total Return')
        axes[0, 0].set_ylabel('Frequency')
        axes[0, 0].set_title('Distribution of Returns')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)

        # 2. Box plot
        sharpe_ratios = [r['sharpe_ratio'] for r in self.simulation_results]
        axes[0, 1].boxplot([returns, sharpe_ratios])
        axes[0, 1].set_xticklabels(['Returns', 'Sharpe Ratio'])
        axes[0, 1].set_ylabel('Value')
        axes[0, 1].set_title('Performance Metrics Distribution')
        axes[0, 1].grid(True, alpha=0.3)

        # 3. Scatter plot: Returns vs Sharpe
        axes[1, 0].scatter(returns, sharpe_ratios, alpha=0.5)
        axes[1, 0].set_xlabel('Total Return')
        axes[1, 0].set_ylabel('Sharpe Ratio')
        axes[1, 0].set_title('Return vs Sharpe Ratio')
        axes[1, 0].grid(True, alpha=0.3)

        # 4. Cumulative distribution
        sorted_returns = sorted(returns)
        cumulative = np.arange(1, len(sorted_returns) + 1) / len(sorted_returns)
        axes[1, 1].plot(sorted_returns, cumulative)
        axes[1, 1].axhline(self.confidence_level, color='red', linestyle='--',
                          label=f'{self.confidence_level:.0%} Confidence')
        axes[1, 1].set_xlabel('Total Return')
        axes[1, 1].set_ylabel('Cumulative Probability')
        axes[1, 1].set_title('Cumulative Distribution Function')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Plot saved to {save_path}")

        if show_plot:
            plt.show()
        else:
            plt.close()

    def get_percentile_scenarios(
        self,
        percentiles: List[float] = [5, 25, 50, 75, 95]
    ) -> Dict[float, Dict[str, Any]]:
        """
        Get specific percentile scenarios

        Args:
            percentiles: List of percentile values

        Returns:
            Dictionary mapping percentiles to scenario details
        """
        if not self.simulation_results:
            return {}

        returns = [r['total_return'] for r in self.simulation_results]
        scenarios = {}

        for p in percentiles:
            percentile_return = np.percentile(returns, p)
            # Find closest scenario
            closest_idx = min(
                range(len(returns)),
                key=lambda i: abs(returns[i] - percentile_return)
            )
            scenarios[p] = self.simulation_results[closest_idx]

        return scenarios
