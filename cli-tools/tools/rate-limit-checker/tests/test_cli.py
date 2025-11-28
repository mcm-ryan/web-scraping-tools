"""
Command-line interface tests.
"""

import pytest
import sys
from unittest.mock import patch, MagicMock
from rate_limit_checker.core import main


@pytest.mark.cli
class TestCommandLineInterface:
    """Test the command-line interface functionality."""
    
    def test_missing_url_argument(self):
        """Test that missing URL argument shows help."""
        with patch.object(sys, 'argv', ['rate-limit-checker']):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 2  # argparse error code
    
    def test_help_argument(self):
        """Test that --help argument works."""
        with patch.object(sys, 'argv', ['rate-limit-checker', '--help']):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 0  # help exit code
    
    def test_version_argument(self):
        """Test that --version argument works."""
        with patch.object(sys, 'argv', ['rate-limit-checker', '--version']):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 0  # version exit code
    
    @patch('rate_limit_checker.core.check_rate_limits')
    def test_basic_url_argument(self, mock_test):
        """Test basic URL argument parsing."""
        mock_test.return_value = {'rate_limited': False}
        
        with patch.object(sys, 'argv', ['rate-limit-checker', 'https://example.com']):
            with pytest.raises(SystemExit) as exc_info:
                main()
            
            mock_test.assert_called_once_with(
                url='https://example.com',
                num_requests=50,
                delay=0.1,
                timeout=10,
                user_agent=None,
                verbose=True,
                stop_on_rate_limit=True
            )
            assert exc_info.value.code == 0  # No rate limiting detected
    
    @patch('rate_limit_checker.core.check_rate_limits')
    def test_all_arguments(self, mock_test):
        """Test parsing of all command-line arguments."""
        mock_test.return_value = {'rate_limited': False}
        
        args = [
            'rate-limit-checker',
            'https://example.com',
            '-n', '100',
            '-d', '0.05',
            '-t', '30',
            '--user-agent', 'TestBot/1.0',
            '--quiet'
        ]
        
        with patch.object(sys, 'argv', args):
            with pytest.raises(SystemExit) as exc_info:
                main()
            
            mock_test.assert_called_once_with(
                url='https://example.com',
                num_requests=100,
                delay=0.05,
                timeout=30,
                user_agent='TestBot/1.0',
                verbose=False,
                stop_on_rate_limit=True
            )
            assert exc_info.value.code == 0
    
    @patch('rate_limit_checker.core.check_rate_limits')
    def test_rate_limited_exit_code(self, mock_test):
        """Test exit code when rate limiting is detected."""
        mock_test.return_value = {'rate_limited': True}
        
        with patch.object(sys, 'argv', ['rate-limit-checker', 'https://example.com']):
            with pytest.raises(SystemExit) as exc_info:
                main()
            
            assert exc_info.value.code == 1  # Rate limiting detected
    
    @patch('rate_limit_checker.core.check_rate_limits')
    def test_value_error_exit_code(self, mock_test):
        """Test exit code for ValueError (invalid arguments)."""
        mock_test.side_effect = ValueError("Invalid URL")
        
        with patch.object(sys, 'argv', ['rate-limit-checker', 'invalid-url']):
            with patch('builtins.print') as mock_print:
                with pytest.raises(SystemExit) as exc_info:
                    main()
                
                mock_print.assert_called_with("Error: Invalid URL", file=sys.stderr)
                assert exc_info.value.code == 2  # Configuration error
    
    @patch('rate_limit_checker.core.check_rate_limits')
    def test_keyboard_interrupt_exit_code(self, mock_test):
        """Test exit code for KeyboardInterrupt (Ctrl+C)."""
        mock_test.side_effect = KeyboardInterrupt()
        
        with patch.object(sys, 'argv', ['rate-limit-checker', 'https://example.com']):
            with patch('builtins.print') as mock_print:
                with pytest.raises(SystemExit) as exc_info:
                    main()
                
                mock_print.assert_called_with("\nTest interrupted by user", file=sys.stderr)
                assert exc_info.value.code == 130  # Keyboard interrupt
    
    def test_invalid_numeric_arguments(self):
        """Test handling of invalid numeric arguments."""
        # Test invalid num-requests
        with patch.object(sys, 'argv', ['rate-limit-checker', 'https://example.com', '-n', 'invalid']):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 2  # argparse error
        
        # Test invalid delay
        with patch.object(sys, 'argv', ['rate-limit-checker', 'https://example.com', '-d', 'invalid']):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 2  # argparse error
        
        # Test invalid timeout
        with patch.object(sys, 'argv', ['rate-limit-checker', 'https://example.com', '-t', 'invalid']):
            with pytest.raises(SystemExit) as exc_info:
                main()
            assert exc_info.value.code == 2  # argparse error
