#!/usr/bin/env python3
"""
Test runner for xlsx-to-csv with comprehensive testing options.

This script runs all test suites with different configurations and provides
detailed reporting on test coverage and performance.
"""

import unittest
import sys
import os
import time
from pathlib import Path
import argparse

# Add the package to the path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Import specific test classes
from tests.test_basic import TestBasicFunctionality, TestQuickIntegration
from tests.test_core import (
    TestDataProcessing, TestFileOperations, TestArgumentParsing, 
    TestValidation, TestMultiSheetHandling, TestErrorHandling
)
from tests.test_cli import TestCLIIntegration, TestCLIEdgeCases
from tests.test_performance import TestPerformance, TestStressConditions


class ColoredTextTestResult(unittest.TextTestResult):
    """Enhanced test result with colored output and timing."""
    
    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.test_start_time = None
        self.slow_tests = []
        self._verbosity = verbosity  # Store verbosity explicitly
        
    def startTest(self, test):
        super().startTest(test)
        self.test_start_time = time.time()
        if self._verbosity > 1:
            self.stream.write(f"Running {test} ... ")
            self.stream.flush()
    
    def addSuccess(self, test):
        super().addSuccess(test)
        duration = time.time() - self.test_start_time
        if duration > 5.0:  # Flag slow tests
            self.slow_tests.append((test, duration))
        
        if self._verbosity > 1:
            self.stream.write(f"OK ({duration:.2f}s)\n")
    
    def addError(self, test, err):
        super().addError(test, err)
        if self._verbosity > 1:
            duration = time.time() - self.test_start_time
            self.stream.write(f"ERROR ({duration:.2f}s)\n")
    
    def addFailure(self, test, err):
        super().addFailure(test, err)
        if self._verbosity > 1:
            duration = time.time() - self.test_start_time
            self.stream.write(f"FAIL ({duration:.2f}s)\n")


class TestSuite:
    """Manages different test suite configurations."""
    
    def __init__(self):
        self.suites = {
            'basic': self._create_basic_suite,
            'core': self._create_core_suite,
            'cli': self._create_cli_suite,
            'performance': self._create_performance_suite,
            'all': self._create_all_suite,
            'quick': self._create_quick_suite
        }
    
    def _create_basic_suite(self):
        """Create basic functionality test suite."""
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        suite.addTest(loader.loadTestsFromTestCase(TestBasicFunctionality))
        suite.addTest(loader.loadTestsFromTestCase(TestQuickIntegration))
        return suite
    
    def _create_core_suite(self):
        """Create core functionality test suite."""
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        suite.addTest(loader.loadTestsFromTestCase(TestDataProcessing))
        suite.addTest(loader.loadTestsFromTestCase(TestFileOperations))
        suite.addTest(loader.loadTestsFromTestCase(TestArgumentParsing))
        suite.addTest(loader.loadTestsFromTestCase(TestValidation))
        suite.addTest(loader.loadTestsFromTestCase(TestMultiSheetHandling))
        suite.addTest(loader.loadTestsFromTestCase(TestErrorHandling))
        return suite
    
    def _create_cli_suite(self):
        """Create CLI test suite."""
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        suite.addTest(loader.loadTestsFromTestCase(TestCLIIntegration))
        suite.addTest(loader.loadTestsFromTestCase(TestCLIEdgeCases))
        return suite
    
    def _create_performance_suite(self):
        """Create performance test suite."""
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        suite.addTest(loader.loadTestsFromTestCase(TestPerformance))
        suite.addTest(loader.loadTestsFromTestCase(TestStressConditions))
        return suite
    
    def _create_quick_suite(self):
        """Create quick test suite for rapid development."""
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        suite.addTest(loader.loadTestsFromTestCase(TestBasicFunctionality))
        suite.addTest(loader.loadTestsFromTestCase(TestQuickIntegration))
        # Add a few core tests
        core_tests = loader.loadTestsFromTestCase(TestDataProcessing)
        # Just add a couple of quick core tests
        quick_core = unittest.TestSuite()
        for test in core_tests:
            if 'normalize_dates' in str(test) or 'strip_newlines' in str(test):
                quick_core.addTest(test)
        suite.addTest(quick_core)
        return suite
    
    def _create_all_suite(self):
        """Create comprehensive test suite."""
        suite = unittest.TestSuite()
        suite.addTest(self._create_basic_suite())
        suite.addTest(self._create_core_suite())
        suite.addTest(self._create_cli_suite())
        # Note: Performance tests are optional for 'all' to keep it reasonable
        return suite
    
    def get_suite(self, name):
        """Get test suite by name."""
        if name not in self.suites:
            available = ', '.join(self.suites.keys())
            raise ValueError(f"Unknown test suite '{name}'. Available: {available}")
        return self.suites[name]()


def print_test_summary(result, start_time):
    """Print comprehensive test summary."""
    duration = time.time() - start_time
    
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    print(f"Total time: {duration:.2f} seconds")
    
    if hasattr(result, 'slow_tests') and result.slow_tests:
        print("\nSlow tests (>5s):")
        for test, test_duration in result.slow_tests:
            print(f"  {test}: {test_duration:.2f}s")
    
    if result.failures:
        print(f"\nFAILURES ({len(result.failures)}):")
        for test, traceback in result.failures:
            print(f"  {test}")
    
    if result.errors:
        print(f"\nERRORS ({len(result.errors)}):")
        for test, traceback in result.errors:
            print(f"  {test}")
    
    print("="*70)


def main():
    """Main test runner."""
    parser = argparse.ArgumentParser(description='Run xlsx-to-csv tests')
    parser.add_argument(
        'suite',
        nargs='?',
        default='all',
        choices=['basic', 'core', 'cli', 'performance', 'all', 'quick'],
        help='Test suite to run (default: all)'
    )
    parser.add_argument(
        '-v', '--verbosity',
        type=int,
        default=1,
        choices=[0, 1, 2],
        help='Test output verbosity (default: 1)'
    )
    parser.add_argument(
        '--failfast',
        action='store_true',
        help='Stop on first failure or error'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='List available test suites and exit'
    )
    
    args = parser.parse_args()
    
    # List available suites
    if args.list:
        print("Available test suites:")
        print("  basic      - Basic functionality and imports")
        print("  core       - Core functionality (data processing, file operations)")
        print("  cli        - Command-line interface and integration tests")
        print("  performance- Performance and stress tests")
        print("  quick      - Quick subset for development")
        print("  all        - All tests except performance (default)")
        return 0
    
    # Print test configuration
    print("xlsx-to-csv Test Runner")
    print("="*50)
    print(f"Test suite: {args.suite}")
    print(f"Verbosity: {args.verbosity}")
    print(f"Fail fast: {args.failfast}")
    print()
    
    # Check if dependencies are available
    try:
        import pandas
        import openpyxl
        import numpy
        print("✓ All dependencies available")
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Run: pip install pandas openpyxl numpy")
        return 1
    
    # Create and run test suite
    try:
        suite_manager = TestSuite()
        suite = suite_manager.get_suite(args.suite)
        
        # Create test runner
        runner = unittest.TextTestRunner(
            verbosity=args.verbosity,
            failfast=args.failfast,
            resultclass=ColoredTextTestResult
        )
        
        # Run tests
        print(f"Running {args.suite} test suite...\n")
        start_time = time.time()
        result = runner.run(suite)
        
        # Print summary
        print_test_summary(result, start_time)
        
        # Return appropriate exit code
        return 0 if result.wasSuccessful() else 1
        
    except ValueError as e:
        print(f"Error: {e}")
        return 1
    except KeyboardInterrupt:
        print("\nTests interrupted by user")
        return 130
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())