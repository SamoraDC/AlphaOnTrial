"""
Cross-Validation Framework for Time Series

Implements time-series aware cross-validation strategies.
"""

import numpy as np
from typing import Any, Dict, List, Iterator, Tuple, Optional
from sklearn.base import clone
from sklearn.model_selection import TimeSeriesSplit


class CrossValidator:
    """
    Time-series cross-validation framework.

    Implements:
    - Time series split (expanding window)
    - Rolling window cross-validation
    - Purged cross-validation (to avoid data leakage)

    Every split takes ``label_horizon``: the label of sample i is built from
    bars up to i + label_horizon, so training samples that overlap the test
    labels are removed.

    Example:
        >>> cv = CrossValidator(n_splits=5)
        >>> scores = cv.cross_validate(model, X, y, method='time_series')
        >>> print(f"Mean CV score: {scores['mean_score']:.3f}")
    """

    def __init__(self, n_splits: int = 5, test_size: Optional[int] = None):
        """
        Initialize cross-validator.

        Args:
            n_splits: Number of folds
            test_size: Size of test set in each fold
        """
        self.n_splits = n_splits
        self.test_size = test_size
        self.cv_results: Dict = {}

    def time_series_split(
        self,
        n_samples: int,
        label_horizon: int
    ) -> Iterator[Tuple[np.ndarray, np.ndarray]]:
        """
        Generate expanding-window indices with a gap before each test fold.

        Args:
            n_samples: Number of samples in dataset
            label_horizon: Bars ahead that a sample's label reaches

        Yields:
            Tuples of (train_indices, test_indices)
        """
        tscv = TimeSeriesSplit(
            n_splits=self.n_splits, test_size=self.test_size, gap=label_horizon
        )
        for train_idx, test_idx in tscv.split(range(n_samples)):
            yield train_idx, test_idx

    def rolling_window_split(
        self,
        n_samples: int,
        window_size: int,
        label_horizon: int
    ) -> Iterator[Tuple[np.ndarray, np.ndarray]]:
        """
        Generate rolling window indices with a gap before each test fold.

        Args:
            n_samples: Number of samples
            window_size: Size of rolling window
            label_horizon: Bars ahead that a sample's label reaches

        Yields:
            Tuples of (train_indices, test_indices)
        """
        test_size = self.test_size or (n_samples // (self.n_splits + 1))
        step_size = (n_samples - window_size - label_horizon - test_size) // self.n_splits
        step_size = min(max(step_size, 0), test_size)
        if step_size == 0:
            raise ValueError("Not enough samples for the requested window and folds")

        for i in range(self.n_splits):
            train_start = i * step_size
            train_end = train_start + window_size
            test_start = train_end + label_horizon
            test_end = test_start + test_size

            if test_end > n_samples:
                break

            yield np.arange(train_start, train_end), np.arange(test_start, test_end)

    def purged_cross_validation(
        self,
        n_samples: int,
        label_horizon: int,
        embargo_size: int = 0
    ) -> Iterator[Tuple[np.ndarray, np.ndarray]]:
        """
        Purged and embargoed k-fold (Lopez de Prado, 2018, ch. 7).

        Folds after the test fold are used for training, so this estimates
        generalisation; it is not a simulation of trading history.

        Args:
            n_samples: Number of samples
            label_horizon: Bars ahead that a sample's label reaches
            embargo_size: Extra samples removed after the purged zone

        Yields:
            Tuples of (train_indices, test_indices)
        """
        if label_horizon < 0 or embargo_size < 0:
            raise ValueError("label_horizon and embargo_size must be non-negative")

        indices = np.arange(n_samples)
        for test_idx in np.array_split(indices, self.n_splits):
            start, end = test_idx[0], test_idx[-1]
            before = indices[indices + label_horizon < start]
            after = indices[indices > end + label_horizon + embargo_size]
            yield np.concatenate([before, after]), test_idx

    def cross_validate(
        self,
        model,
        X: np.ndarray,
        y: np.ndarray,
        method: str = 'time_series',
        *,
        label_horizon: int,
        scaler: Optional[Any] = None,
        **kwargs
    ) -> Dict:
        """
        Perform cross-validation.

        Args:
            model: Model to validate (must have train and evaluate methods)
            X: Feature array
            y: Target array
            method: CV method ('time_series', 'rolling', 'purged')
            label_horizon: Bars ahead that a sample's label reaches
            scaler: Unfitted scaler; a fresh copy is fitted on each training fold
            **kwargs: Additional parameters for CV method

        Returns:
            Dictionary with CV results
        """
        scores = []
        fold_results = []

        # Get split generator
        if method == 'time_series':
            split_gen = self.time_series_split(len(X), label_horizon)
        elif method == 'rolling':
            window_size = kwargs.get('window_size', len(X) // 2)
            split_gen = self.rolling_window_split(len(X), window_size, label_horizon)
        elif method == 'purged':
            embargo_size = kwargs.get('embargo_size', 0)
            split_gen = self.purged_cross_validation(
                len(X), label_horizon, embargo_size
            )
        else:
            raise ValueError(f"Unknown CV method: {method}")

        # Perform cross-validation
        for fold, (train_idx, test_idx) in enumerate(split_gen, 1):
            X_train, X_test = X[train_idx], X[test_idx]
            y_train, y_test = y[train_idx], y[test_idx]

            if scaler is not None:
                fold_scaler = clone(scaler).fit(X_train)
                X_train = fold_scaler.transform(X_train)
                X_test = fold_scaler.transform(X_test)

            # Train model
            model.train(X_train, y_train)

            # Evaluate
            metrics = model.evaluate(X_test, y_test)

            # Store results
            fold_results.append({
                'fold': fold,
                'train_size': len(X_train),
                'test_size': len(X_test),
                'metrics': metrics
            })

            # Store primary score (first metric)
            primary_metric = list(metrics.values())[0]
            scores.append(primary_metric)

        # Calculate statistics
        results = {
            'method': method,
            'n_folds': len(fold_results),
            'fold_results': fold_results,
            'scores': scores,
            'mean_score': np.mean(scores),
            'std_score': np.std(scores),
            'min_score': np.min(scores),
            'max_score': np.max(scores)
        }

        self.cv_results = results
        return results

    def get_cv_report(self) -> str:
        """
        Generate cross-validation report.

        Returns:
            Formatted string with CV results
        """
        if not self.cv_results:
            return "No CV results available"

        report = []
        report.append("=" * 60)
        report.append("CROSS-VALIDATION REPORT")
        report.append("=" * 60)
        report.append(f"Method: {self.cv_results['method']}")
        report.append(f"Number of folds: {self.cv_results['n_folds']}")
        report.append("")
        report.append("CV Scores:")
        report.append(f"  Mean: {self.cv_results['mean_score']:.4f}")
        report.append(f"  Std:  {self.cv_results['std_score']:.4f}")
        report.append(f"  Min:  {self.cv_results['min_score']:.4f}")
        report.append(f"  Max:  {self.cv_results['max_score']:.4f}")
        report.append("")
        report.append("Fold Details:")

        for fold_result in self.cv_results['fold_results']:
            report.append(f"  Fold {fold_result['fold']}:")
            report.append(f"    Train size: {fold_result['train_size']}")
            report.append(f"    Test size:  {fold_result['test_size']}")
            report.append(f"    Metrics: {fold_result['metrics']}")

        report.append("=" * 60)

        return "\n".join(report)
