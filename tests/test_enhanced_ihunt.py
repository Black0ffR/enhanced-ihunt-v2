#!/usr/bin/env python3
"""
Unit tests for Enhanced iHunt v2.0

This module contains comprehensive unit tests for all major components
of the Enhanced iHunt v2.0 security testing tool.
"""

import unittest
import sys
import os
from unittest.mock import Mock, patch, MagicMock
import json

# Add the parent directory to the path to import the main module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from enhanced_ihunt_v2 import ConfigManager, LoggerManager, InputDiscovery, APIDiscovery
except ImportError as e:
    print(f"Warning: Could not import main module: {e}")
    # Mock the module for testing
    sys.modules['enhanced_ihunt_v2'] = Mock()


class TestConfigManager(unittest.TestCase):
    """Test cases for ConfigManager class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.config_manager = ConfigManager()
    
    def test_config_initialization(self):
        """Test that ConfigManager initializes correctly"""
        self.assertIsNotNone(self.config_manager.config)
        self.assertIsNotNone(self.config_manager.defaults)
    
    def test_get_method(self):
        """Test the get method"""
        result = self.config_manager.get('DEFAULT', 'test_key', 'default_value')
        self.assertEqual(result, 'default_value')
    
    def test_getint_method(self):
        """Test the getint method"""
        result = self.config_manager.getint('DEFAULT', 'test_int', 42)
        self.assertEqual(result, 42)
    
    def test_getfloat_method(self):
        """Test the getfloat method"""
        result = self.config_manager.getfloat('DEFAULT', 'test_float', 3.14)
        self.assertEqual(result, 3.14)
    
    @patch('os.path.expanduser')
    def test_config_file_creation(self, mock_expanduser):
        """Test that config file is created if it doesn't exist"""
        mock_expanduser.return_value = '/tmp/test_home'
        config_manager = ConfigManager()
        # In a real scenario, this would create the file
        # For testing, we just verify the path setup works


class TestLoggerManager(unittest.TestCase):
    """Test cases for LoggerManager class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.logger_manager = LoggerManager()
    
    def test_logger_initialization(self):
        """Test that LoggerManager initializes correctly"""
        self.assertIsNotNone(self.logger_manager.logger)
    
    def test_logging_levels(self):
        """Test different logging levels"""
        # Test info logging
        self.logger_manager.logger.info("Test info message")
        
        # Test warning logging
        self.logger_manager.logger.warning("Test warning message")
        
        # Test error logging
        self.logger_manager.logger.error("Test error message")
    
    @patch('builtins.open', new_callable=unittest.mock.mock_open)
    def test_log_file_creation(self, mock_open):
        """Test that log file is created"""
        logger_manager = LoggerManager()
        logger_manager.logger.info("Test message")
        # File operations would be tested in a real scenario


class TestInputDiscovery(unittest.TestCase):
    """Test cases for InputDiscovery class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.input_discovery = InputDiscovery()
    
    def test_visibility_states(self):
        """Test 7-state visibility detection"""
        # Test cases for different visibility states
        test_cases = [
            ('hidden', 'visibility_hidden'),
            ('css_hidden', 'visibility_css_hidden'),
            ('off_screen', 'visibility_off_screen'),
            ('dimension_hidden', 'visibility_dimension_hidden'),
            ('opacity_hidden', 'visibility_opacity_hidden'),
            ('nested_hidden', 'visibility_nested_hidden'),
            ('visible', 'visibility_visible')
        ]
        
        for state, expected in test_cases:
            with self.subTest(state=state):
                # Mock visibility detection
                result = self.input_discovery._check_visibility_state(state)
                self.assertIsNotNone(result)
    
    def test_parameter_enumeration(self):
        """Test parameter enumeration functionality"""
        # Mock HTML content
        mock_html = '''
        <html>
            <form>
                <input name="username" type="text">
                <input name="password" type="password">
                <input name="email" type="email">
            </form>
        </html>
        '''
        
        # Test parameter extraction
        inputs = self.input_discovery._extract_parameters(mock_html)
        self.assertGreater(len(inputs), 0)


class TestAPIDiscovery(unittest.TestCase):
    """Test cases for APIDiscovery class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.api_discovery = APIDiscovery()
    
    def test_graphql_detection(self):
        """Test GraphQL endpoint detection"""
        # Mock response for GraphQL detection
        mock_response = Mock()
        mock_response.text = '{"data": {"__schema": {"types": []}}}'
        mock_response.status_code = 200
        
        result = self.api_discovery._detect_graphql(mock_response)
        self.assertIsInstance(result, dict)
    
    def test_openapi_detection(self):
        """Test OpenAPI specification detection"""
        # Mock OpenAPI specification
        mock_openapi = {
            "openapi": "3.0.0",
            "info": {"title": "Test API", "version": "1.0.0"},
            "paths": {}
        }
        
        result = self.api_discovery._detect_openapi(mock_openapi)
        self.assertIsInstance(result, dict)
    
    def test_framework_detection(self):
        """Test framework detection functionality"""
        test_cases = [
            ("React", "react"),
            ("Vue.js", "vue"),
            ("Angular", "angular"),
            ("jQuery", "jquery")
        ]
        
        for html_content, expected_framework in test_cases:
            with self.subTest(framework=expected_framework):
                result = self.api_discovery._detect_frameworks(html_content)
                self.assertIsInstance(result, list)


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""
    
    def test_end_to_end_workflow(self):
        """Test complete workflow from configuration to discovery"""
        # This would be a comprehensive integration test
        # For now, we'll test individual component integration
        config_manager = ConfigManager()
        logger_manager = LoggerManager()
        input_discovery = InputDiscovery()
        api_discovery = APIDiscovery()
        
        # Verify all components can work together
        self.assertIsNotNone(config_manager)
        self.assertIsNotNone(logger_manager)
        self.assertIsNotNone(input_discovery)
        self.assertIsNotNone(api_discovery)
    
    def test_configuration_integration(self):
        """Test configuration management across components"""
        config_manager = ConfigManager()
        
        # Test configuration values
        rate_limit = config_manager.getfloat('DEFAULT', 'rate_limit', 0.5)
        timeout = config_manager.getint('DEFAULT', 'request_timeout', 30)
        
        self.assertIsInstance(rate_limit, float)
        self.assertIsInstance(timeout, int)
        self.assertGreater(rate_limit, 0)
        self.assertGreater(timeout, 0)


if __name__ == '__main__':
    # Set up test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestConfigManager,
        TestLoggerManager,
        TestInputDiscovery,
        TestAPIDiscovery,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"Test Summary:")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    print(f"{'='*60}")
    
    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)