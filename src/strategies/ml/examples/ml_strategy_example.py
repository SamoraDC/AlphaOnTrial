"""
ML-Based Trading Strategy Example

Demonstrates complete ML strategy workflow:
1. Load and prepare market data
2. Engineer features
3. Train prediction model
4. Validate model
5. Generate trading signals
6. Backtest strategy
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent.parent))

from src.strategies.ml.features.feature_engineering import FeatureEngineer, FeatureConfig
from src.strategies.ml.models.price_predictor import PricePredictor
from src.strategies.ml.models.trend_classifier import TrendClassifier
from sklearn.preprocessing import StandardScaler

from src.utils.signal_returns import summarize
from src.strategies.ml.validation.cross_validator import CrossValidator


class MLTradingStrategy:
    """
    Complete ML-based trading strategy example.

    This strategy combines:
    - Feature engineering
    - Price prediction (regression)
    - Trend classification
    - Risk management
    - Backtesting

    Example:
        >>> strategy = MLTradingStrategy('AAPL')
        >>> strategy.load_data('data/aapl_1h.csv')
        >>> strategy.train_models()
        >>> signals = strategy.generate_signals()
        >>> results = strategy.backtest()
    """

    def __init__(
        self,
        symbol: str,
        model_type: str = 'random_forest',
        lookback_periods: list = None
    ):
        """
        Initialize ML trading strategy.

        Args:
            symbol: Trading symbol
            model_type: Type of ML model ('random_forest', 'gradient_boosting')
            lookback_periods: Periods for feature engineering
        """
        self.symbol = symbol
        self.model_type = model_type

        # Initialize feature engineer
        config = FeatureConfig(
            lookback_periods=lookback_periods or [5, 10, 20, 50],
            technical_indicators=['sma', 'ema', 'rsi', 'macd', 'bbands'],
            statistical_features=['returns', 'volatility', 'volume_ratio']
        )
        self.feature_engineer = FeatureEngineer(config)

        # Initialize models
        self.price_model = PricePredictor(model_type=model_type)
        self.trend_model = TrendClassifier(model_type=model_type)

        # Data storage
        self.raw_data: pd.DataFrame = None
        self.features: pd.DataFrame = None
        self.X: np.ndarray = None
        self.y_price: np.ndarray = None
        self.y_trend: np.ndarray = None

    def load_data(self, data_path: str = None, df: pd.DataFrame = None) -> None:
        """
        Load market data.

        Args:
            data_path: Path to CSV file with OHLCV data
            df: Or pass DataFrame directly
        """
        if data_path:
            self.raw_data = pd.read_csv(data_path, index_col=0, parse_dates=True)
        elif df is not None:
            self.raw_data = df
        else:
            # Generate synthetic data for demonstration
            self.raw_data = self._generate_synthetic_data()

        print(f"Loaded {len(self.raw_data)} bars of {self.symbol} data")

    def _generate_synthetic_data(self, n_samples: int = 1000) -> pd.DataFrame:
        """Generate synthetic OHLCV data for testing."""
        np.random.seed(42)

        # Generate price with trend and noise
        trend = np.linspace(100, 150, n_samples)
        noise = np.random.normal(0, 2, n_samples)
        close = trend + noise.cumsum() * 0.1

        # Generate OHLC
        high = close + np.random.uniform(0, 2, n_samples)
        low = close - np.random.uniform(0, 2, n_samples)
        open_price = close + np.random.normal(0, 1, n_samples)

        # Generate volume
        volume = np.random.uniform(100000, 1000000, n_samples)

        # Create DataFrame
        dates = pd.date_range('2024-01-01', periods=n_samples, freq='1h')
        df = pd.DataFrame({
            'open': open_price,
            'high': high,
            'low': low,
            'close': close,
            'volume': volume
        }, index=dates)

        return df

    def engineer_features(self) -> None:
        """Engineer features from raw data."""
        print("Engineering features...")
        self.features = self.feature_engineer.engineer_features(self.raw_data)
        print(f"Created {len(self.feature_engineer.feature_names)} features")

    def prepare_datasets(self) -> None:
        """Prepare unscaled datasets; scalers are fitted inside each fold."""
        print("Preparing datasets...")

        self.X, self.y_price = self.feature_engineer.prepare_ml_dataset(
            self.features, target_col='next_return'
        )
        self.y_trend = self.y_price

        print(f"Dataset shape: {self.X.shape}")
        print(f"Samples: {len(self.X)}")

    def train_models(self, n_splits: int = 5) -> Dict:
        """
        Cross-validate both models with a walk-forward split.

        Args:
            n_splits: Number of forward folds

        Returns:
            Dictionary with validation results
        """
        results = {}
        cv = CrossValidator(n_splits=n_splits)
        for name, model, target in (
            ('price_model', self.price_model, self.y_price),
            ('trend_model', self.trend_model, self.y_trend),
        ):
            results[name] = cv.cross_validate(
                model, self.X, target, method='time_series',
                label_horizon=1, scaler=StandardScaler()
            )
            print(cv.get_cv_report())
        return results

    def generate_signals(
        self,
        confidence_threshold: float = 0.6,
        n_splits: int = 5,
        min_train_size: int = 250
    ) -> pd.DataFrame:
        """
        Walk-forward, out-of-sample trading signals.

        Each block is predicted by a scaler and model fitted only on earlier
        bars whose labels were already known.

        Args:
            confidence_threshold: Minimum class probability for a position
            n_splits: Number of refits
            min_train_size: Bars reserved for the first training window

        Returns:
            DataFrame indexed by bar time, covering out-of-sample bars only
        """
        horizon = 1
        if min_train_size + n_splits > len(self.X):
            raise ValueError("Not enough samples for walk-forward signals")
        frames = []
        for test in np.array_split(np.arange(min_train_size, len(self.X)), n_splits):
            train_end = test[0] - horizon
            scaler = StandardScaler().fit(self.X[:train_end])
            X_train = scaler.transform(self.X[:train_end])
            X_test = scaler.transform(self.X[test])
            self.price_model.train(X_train, self.y_price[:train_end])
            self.trend_model.train(X_train, self.y_trend[:train_end])
            trend, confident = self.trend_model.predict_with_confidence(
                X_test, threshold=confidence_threshold
            )
            frames.append(pd.DataFrame({
                'predicted_return': self.price_model.predict(X_test),
                'trend': trend,
                'confidence': confident,
                'forward_return': self.y_price[test],
            }, index=self.features.index[test]))

        signals = pd.concat(frames)
        signals['signal'] = 0  # Hold
        signals.loc[(signals['trend'] == 2) & signals['confidence'], 'signal'] = 1
        signals.loc[(signals['trend'] == 0) & signals['confidence'], 'signal'] = -1
        return signals

    def backtest(
        self,
        signals: pd.DataFrame = None,
        initial_capital: float = 100000,
        cost_bps: float = 5.0,
        periods_per_year: int = 252
    ) -> Dict:
        """
        Backtest the out-of-sample signals net of turnover costs.

        The position chosen at the close of bar t earns the return from t to
        t+1 (an idealised fill at that close).

        Args:
            signals: Output of generate_signals
            initial_capital: Starting capital
            cost_bps: Cost per unit of turnover, in basis points
            periods_per_year: Bars per year (252 daily, about 1638 hourly)

        Returns:
            Backtest results
        """
        if signals is None:
            signals = self.generate_signals()

        position = signals['signal'].astype(float)
        turnover = position.diff().abs().fillna(position.abs())
        net = position * signals['forward_return'] - turnover * cost_bps / 1e4

        summary = summarize(net, periods_per_year)
        active = net[position != 0]
        results = {
            'initial_capital': initial_capital,
            'final_value': initial_capital * (1 + summary['total_return']),
            **summary,
            'turnover': float(turnover.sum()),
            'positive_active_periods': float((active > 0).mean()) if len(active) else 0.0,
        }

        print("\nOut-of-sample, net of costs:")
        for key, value in results.items():
            print(f"  {key}: {value:.4f}")

        return results

    def save_models(self, output_dir: str = 'models') -> None:
        """Save trained models."""
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        self.price_model.save_model(f"{output_dir}/{self.symbol}_price_model")
        self.trend_model.save_model(f"{output_dir}/{self.symbol}_trend_model")

        print(f"\nModels saved to {output_dir}/")


def main():
    """Run complete ML strategy example."""
    print("="*60)
    print("ML TRADING STRATEGY EXAMPLE")
    print("="*60)

    # Initialize strategy
    strategy = MLTradingStrategy('AAPL', model_type='random_forest')

    # Load data (using synthetic data for demo)
    strategy.load_data()

    # Engineer features
    strategy.engineer_features()

    # Prepare datasets
    strategy.prepare_datasets()

    # Walk-forward validation
    strategy.train_models()

    # Out-of-sample signals and backtest
    signals = strategy.generate_signals(confidence_threshold=0.6)
    strategy.backtest(signals)

    # Save models
    strategy.save_models('models')

    print("\n" + "="*60)
    print("STRATEGY EXECUTION COMPLETE")
    print("="*60)


if __name__ == '__main__':
    main()
