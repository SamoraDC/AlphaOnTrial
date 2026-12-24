"""
Test suite for RustAlgorithmTrading project.

This package contains comprehensive tests for both Python and Rust components:
- Unit tests: Individual component testing
- Integration tests: End-to-end workflow testing
- Property-based tests: Invariant validation
- Performance tests: Benchmarking and profiling
"""

import sys

# Imported before conftest.py and the tests: a test run writes no __pycache__
sys.dont_write_bytecode = True
