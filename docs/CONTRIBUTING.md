# Contributing Guidelines

## Enhanced iHunt v2.0 Contributing Guide

Thank you for your interest in contributing to Enhanced iHunt v2.0! This document provides guidelines for contributing to the project, including code standards, testing procedures, and security considerations.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Security Contributions](#security-contributions)
- [Pull Request Process](#pull-request-process)
- [Issue Guidelines](#issue-guidelines)

## Code of Conduct

This project adheres to the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code.

### Key Points
- Be respectful and inclusive
- Focus on constructive feedback
- Respect differing viewpoints
- Show empathy toward other contributors
- Report security issues privately

## Getting Started

### Ways to Contribute

1. **Bug Reports**: Report bugs through GitHub Issues
2. **Feature Requests**: Suggest new features or improvements
3. **Code Contributions**: Submit bug fixes or new features
4. **Documentation**: Improve documentation, examples, or guides
5. **Security**: Report security vulnerabilities responsibly
6. **Testing**: Help test new features and releases
7. **Reviews**: Review pull requests from other contributors

### Prerequisites

Before contributing, ensure you have:

- **Python 3.8+** installed
- **Git** for version control
- **Basic understanding** of web security concepts
- **Authorization** for testing any targets you use

## Development Setup

### Fork and Clone

```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/Black0ffR/enhanced-ihunt-v2.git
cd enhanced-ihunt-v2

# Add upstream remote
git remote add upstream https://github.com/ORIGINAL_USERNAME/enhanced-ihunt-v2.git
```

### Virtual Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Install in development mode
pip install -e .
```

### Pre-commit Hooks (Optional)

```bash
# Install pre-commit hooks
pip install pre-commit
pre-commit install

# Run on all files
pre-commit run --all-files
```

### Development Dependencies

```bash
# requirements-dev.txt
pytest>=7.0.0
pytest-cov>=4.0.0
black>=23.0.0
flake8>=6.0.0
mypy>=1.0.0
bandit[toml]>=1.7.0
safety>=2.0.0
pre-commit>=3.0.0
```

## Coding Standards

### Python Style Guide

We follow **PEP 8** with the following modifications:

- **Line Length**: 127 characters maximum
- **Indentation**: 4 spaces (no tabs)
- **Naming Conventions**:
  - Classes: `PascalCase`
  - Functions/Variables: `snake_case`
  - Constants: `UPPER_SNAKE_CASE`
  - Private methods: `_leading_underscore`

### Code Example

```python
# Good code style
class ConfigManager:
    """Manages configuration settings for the scanner."""
    
    def __init__(self, config_file: Optional[str] = None) -> None:
        """Initialize configuration manager.
        
        Args:
            config_file: Path to configuration file
        """
        self.config_file = config_file
        self._config = {}
        self._load_defaults()
    
    def get(self, section: str, key: str, fallback: Any = None) -> Any:
        """Get configuration value with fallback.
        
        Args:
            section: Configuration section name
            key: Configuration key name
            fallback: Default value if key not found
            
        Returns:
            Configuration value or fallback
            
        Raises:
            ConfigError: If section or key is invalid
        """
        return self._config.get(section, {}).get(key, fallback)
```

### Documentation Standards

1. **Docstrings**: Use Google-style docstrings
2. **Type Hints**: Include type hints for all functions
3. **README Updates**: Update documentation for new features
4. **API Docs**: Update API documentation when changing interfaces

### Import Organization

```python
# Standard library imports
import json
import logging
from typing import Dict, List, Optional, Any

# Third-party imports
import requests
from bs4 import BeautifulSoup
import yaml

# Local imports
from .config import ConfigManager
from .logger import LoggerManager
from .discovery import InputDiscovery, APIDiscovery
```

## Testing Guidelines

### Test Structure

```python
import unittest
from unittest.mock import Mock, patch
from enhanced_ihunt_v2 import EnhancedIHunt

class TestEnhancedIHunt(unittest.TestCase):
    """Test cases for EnhancedIHunt class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.scanner = EnhancedIHunt()
        self.config = {
            'url': 'http://test.example.com',
            'mode': 'on-the-go'
        }
    
    def test_scan_initialization(self):
        """Test scan initialization."""
        self.assertIsNotNone(self.scanner.config_manager)
        self.assertIsNotNone(self.scanner.logger)
    
    @patch('enhanced_ihunt_v2.requests.get')
    def test_url_scanning(self, mock_get):
        """Test URL scanning functionality."""
        # Mock response
        mock_response = Mock()
        mock_response.text = '<html><form><input name="test"></form></html>'
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        # Test scan
        results = self.scanner.scan(self.config)
        
        # Assertions
        mock_get.assert_called_once()
        self.assertIsInstance(results, list)
```

### Test Coverage Requirements

- **Minimum Coverage**: 85% code coverage
- **Critical Paths**: 100% coverage for security-critical functions
- **New Features**: Tests required for all new functionality

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=enhanced_ihunt_v2 --cov-report=html

# Run specific test file
python -m pytest tests/test_enhanced_ihunt.py -v

# Run with verbose output
python -m pytest tests/ -v --tb=short
```

### Test Data

```python
# tests/test_data/sample_responses.py
SAMPLE_HTML_RESPONSES = {
    'basic_form': '''
        <html>
            <body>
                <form action="/submit">
                    <input type="text" name="username">
                    <input type="password" name="password">
                    <input type="email" name="email">
                    <button type="submit">Submit</button>
                </form>
            </body>
        </html>
    ''',
    'hidden_inputs': '''
        <html>
            <input type="hidden" name="csrf_token" value="abc123">
            <input type="hidden" name="session_id" value="xyz789">
        </html>
    '''
}

SAMPLE_API_RESPONSES = {
    'graphql_introspection': {
        "data": {
            "__schema": {
                "types": [
                    {
                        "name": "Query",
                        "fields": [
                            {"name": "users", "type": {"name": "User"}}
                        ]
                    }
                ]
            }
        }
    },
    'openapi_spec': {
        "openapi": "3.0.0",
        "info": {"title": "Test API", "version": "1.0.0"},
        "paths": {
            "/users": {
                "get": {
                    "summary": "Get users",
                    "parameters": [{"name": "limit", "in": "query"}]
                }
            }
        }
    }
}
```

## Security Contributions

### Security Review Process

1. **Code Review**: All security-related code requires review
2. **Security Testing**: Security features must include tests
3. **Vulnerability Assessment**: Regular security audits
4. **Responsible Disclosure**: Private issue reporting for vulnerabilities

### Security Testing Guidelines

```python
def test_sql_injection_protection(self):
    """Test SQL injection protection mechanisms."""
    sql_payloads = [
        "' OR '1'='1",
        "'; DROP TABLE users; --",
        "1' UNION SELECT * FROM users--"
    ]
    
    for payload in sql_payloads:
        with self.subTest(payload=payload):
            result = self.scanner._test_payload(payload)
            self.assertNotIn('sql', result.get('vulnerabilities', []))
```

### Security-Sensitive Code

All security-sensitive code must include:

1. **Input Validation**: Strict validation of all inputs
2. **Output Sanitization**: Proper escaping of outputs
3. **Access Controls**: Authorization checks
4. **Logging**: Security-relevant event logging
5. **Error Handling**: Secure error handling

### Security Test Cases

```python
class TestSecurityFeatures(unittest.TestCase):
    """Security-focused test cases."""
    
    def test_xss_protection(self):
        """Test XSS protection mechanisms."""
        xss_payloads = [
            '<script>alert("XSS")</script>',
            '"><script>alert("XSS")</script>',
            "javascript:alert('XSS')"
        ]
        
        for payload in xss_payloads:
            result = self.scanner._sanitize_input(payload)
            self.assertNotIn('<script>', result)
            self.assertNotIn('javascript:', result)
    
    def test_path_traversal_protection(self):
        """Test path traversal protection."""
        traversal_payloads = [
            '../../../etc/passwd',
            '..\\..\\..\\windows\\system32\\drivers\\etc\\hosts',
            '/%2e%2e/%2e%2e/%2e%2e/etc/passwd'
        ]
        
        for payload in traversal_payloads:
            result = self.scanner._validate_path(payload)
            self.assertIsNone(result)  # Should be blocked
```

## Pull Request Process

### Before Submitting

1. **Code Quality**: Run all quality checks
2. **Tests**: Ensure all tests pass
3. **Documentation**: Update documentation
4. **Security**: Review security implications
5. **Changelog**: Note any breaking changes

### Quality Checks

```bash
# Code formatting
black enhanced_ihunt_v2.py
flake8 enhanced_ihunt_v2.py
isort enhanced_ihunt_v2.py

# Type checking
mypy enhanced_ihunt_v2.py --ignore-missing-imports

# Security scanning
bandit -r enhanced_ihunt_v2.py

# Dependency security
safety check

# Run tests
python -m pytest tests/ -v
```

### Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix (non-breaking change)
- [ ] New feature (non-breaking change)
- [ ] Breaking change (fix or feature that causes existing functionality to not work as expected)
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Security review completed

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review of code completed
- [ ] Code is well commented
- [ ] Documentation updated
- [ ] Tests added for new functionality
- [ ] No security vulnerabilities introduced

## Breaking Changes
Description of breaking changes and migration path

## Additional Notes
Any additional information for reviewers
```

### Review Process

1. **Automated Checks**: All CI checks must pass
2. **Code Review**: At least one maintainer review
3. **Security Review**: For security-related changes
4. **Documentation Review**: For documentation changes

### Merge Requirements

- All CI checks passing
- Code review approval
- Security review (if applicable)
- No breaking changes without migration plan
- Documentation updated

## Issue Guidelines

### Bug Reports

```markdown
**Bug Description**
Clear description of the bug

**Reproduction Steps**
1. Step one
2. Step two
3. See error

**Expected Behavior**
What should happen

**Actual Behavior**
What actually happens

**Environment**
- Python version: 
- Operating System:
- Enhanced iHunt version:

**Additional Context**
Screenshots, error logs, etc.
```

### Feature Requests

```markdown
**Feature Description**
Clear description of the feature

**Problem Statement**
What problem does this solve?

**Proposed Solution**
How should this work?

**Alternatives Considered**
Other solutions considered

**Additional Context**
Mockups, examples, etc.
```

### Security Issues

**Do not create public issues for security vulnerabilities!**

Email security concerns to: indepthclues@gmail.com

Include:
- Detailed description
- Reproduction steps
- Potential impact
- Suggested fix (if available)

## Development Workflow

### Branch Strategy

```bash
# Feature development
git checkout -b feature/new-discovery-method
# Make changes
git commit -m "feat: add new discovery method"
git push origin feature/new-discovery-method

# Bug fixes
git checkout -b fix/memory-leak-issue
# Fix the bug
git commit -m "fix: resolve memory leak in scanner"
git push origin fix/memory-leak-issue

# Documentation
git checkout -b docs/improve-api-docs
# Update docs
git commit -m "docs: improve API documentation"
git push origin docs/improve-api-docs
```

### Commit Message Format

We use **Conventional Commits**:

```
type(scope): description

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Build/maintenance changes
- `security`: Security improvements

**Examples:**
```bash
feat(discovery): add GraphQL endpoint detection
fix(config): resolve rate limit parsing issue
docs(api): update configuration documentation
security(scan): improve input sanitization
```

## Release Process

### Version Numbering

We follow **Semantic Versioning (SemVer)**:

- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Pre-release Checklist

1. **Tests**: All tests pass
2. **Documentation**: Updated
3. **Security**: Security review completed
4. **Performance**: Performance benchmarks
5. **Dependencies**: Dependency audit completed

### Release Steps

1. Create release branch
2. Update version numbers
3. Update changelog
4. Run final tests
5. Create pull request
6. Merge to main
7. Create GitHub release
8. Publish to PyPI (if applicable)

## Recognition

### Contributors

We maintain a list of contributors in:
- **CONTRIBUTORS.md**: List of all contributors
- **CHANGELOG.md**: Individual contribution history
- **SECURITY.md**: Security contributors

### Contribution Rewards

- **First Contribution**: Welcome package
- **Significant Contribution**: Project recognition
- **Security Contribution**: Security hall of fame
- **Long-term Contributor**: Maintainer invitation

## Communication

### Channels

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General discussion
- **Pull Request Comments**: Code review discussion
- **Security Email**: indepthclues@gmail.com

### Response Times

- **Bug Reports**: 48 hours initial response
- **Feature Requests**: 1 week review
- **Security Issues**: 24 hours initial response
- **Pull Requests**: 1 week review

Thank you for contributing to Enhanced iHunt v2.0! Your contributions help make web security testing more accessible and effective.