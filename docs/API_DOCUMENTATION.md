# API Documentation

## Enhanced iHunt v2.0 API Reference

This document provides detailed API documentation for Enhanced iHunt v2.0, including all classes, methods, and configuration options.

## Table of Contents

- [Core Classes](#core-classes)
- [Configuration Management](#configuration-management)
- [Logging System](#logging-system)
- [Input Discovery](#input-discovery)
- [API Discovery](#api-discovery)
- [Configuration Options](#configuration-options)

## Core Classes

### EnhancedIHunt

Main orchestrator class for the Enhanced iHunt v2.0 tool.

```python
class EnhancedIHunt:
    def __init__(self, config_file=None, scope_file=None):
        """Initialize the Enhanced iHunt scanner
        
        Args:
            config_file (str, optional): Path to configuration file
            scope_file (str, optional): Path to scope file for compliance mode
        """
```

#### Methods

##### scan(config)

Execute a security scan with the provided configuration.

```python
def scan(self, config):
    """Execute security scan
    
    Args:
        config (dict): Scan configuration including URL, mode, and options
        
    Returns:
        list: Discovered inputs with metadata
        
    Raises:
        ValueError: Invalid configuration
        ConnectionError: Unable to connect to target
        AuthorizationError: Target not in authorized scope
    """
```

**Parameters:**
- `url` (str): Target URL to scan
- `mode` (str): Scan mode - 'on-the-go' or 'compliance'
- `rate_limit` (float): Seconds between requests (default: 0.5)
- `timeout` (int): Request timeout in seconds (default: 30)
- `max_retries` (int): Maximum retry attempts (default: 3)
- `custom_payloads` (list, optional): Custom payloads to test
- `framework_detection` (bool): Enable framework detection (default: True)
- `api_discovery` (bool): Enable API endpoint discovery (default: True)
- `export_results` (bool): Export results to file (default: False)

**Returns:**
```python
[
    {
        'name': 'input_name',
        'type': 'text|password|email|url|hidden',
        'visibility': 'visible|hidden|css_hidden|off_screen',
        'confidence': 0.85,
        'payloads_tested': ['<script>alert(1)</script>', ...],
        'vulnerabilities': ['xss', 'sqli'],
        'frameworks': ['react', 'vue'],
        'api_type': 'graphql|openapi|rest'
    }
]
```

##### get_scan_status()

Get the current scan status and progress.

```python
def get_scan_status(self):
    """Get current scan status
    
    Returns:
        dict: Status information including progress and phase
    """
```

##### stop_scan()

Stop the current scan operation.

```python
def stop_scan(self):
    """Stop the current scan operation"""
```

## Configuration Management

### ConfigManager

Manages configuration files and settings with auto-creation and validation.

```python
class ConfigManager:
    def __init__(self, config_file=None):
        """Initialize configuration manager
        
        Args:
            config_file (str, optional): Path to config file
        """
```

#### Methods

##### get(section, key, fallback=None)

Retrieve configuration value.

```python
def get(self, section, key, fallback=None):
    """Get configuration value
    
    Args:
        section (str): Configuration section name
        key (str): Configuration key name
        fallback (any): Default value if key not found
        
    Returns:
        Configuration value or fallback
        
    Raises:
        ConfigError: Invalid section or key
    """
```

##### getint(section, key, fallback=None)

Retrieve integer configuration value.

```python
def getint(self, section, key, fallback=None):
    """Get integer configuration value
    
    Args:
        section (str): Configuration section name
        key (str): Configuration key name
        fallback (int): Default value if key not found
        
    Returns:
        Integer value or fallback
    """
```

##### getfloat(section, key, fallback=None)

Retrieve float configuration value.

```python
def getfloat(self, section, key, fallback=None):
    """Get float configuration value
    
    Args:
        section (str): Configuration section name
        key (str): Configuration key name
        fallback (float): Default value if key not found
        
    Returns:
        Float value or fallback
    """
```

##### set(section, key, value)

Set configuration value.

```python
def set(self, section, key, value):
    """Set configuration value
    
    Args:
        section (str): Configuration section name
        key (str): Configuration key name
        value: Value to set
        
    Raises:
        ConfigError: Invalid section, key, or value
    """
```

##### save()

Save configuration to file.

```python
def save(self):
    """Save configuration to file"""
```

##### reset_to_defaults()

Reset configuration to default values.

```python
def reset_to_defaults(self):
    """Reset configuration to default values"""
```

#### Configuration Sections

**[DEFAULT]**
- `rate_limit` (float): Request rate limit in seconds
- `max_requests_per_minute` (int): Maximum requests per minute
- `request_timeout` (int): Request timeout in seconds
- `connection_timeout` (int): Connection timeout in seconds
- `max_retries` (int): Maximum retry attempts
- `backoff_factor` (float): Exponential backoff factor
- `log_level` (str): Logging level (DEBUG, INFO, WARNING, ERROR)
- `log_file` (str): Log file path
- `user_agent` (str): HTTP User-Agent string

**[DISCOVERY]**
- `static_payloads` (bool): Enable static payload analysis
- `brute_force_depth` (int): Brute force parameter depth
- `common_parameters` (str): Comma-separated common parameters
- `api_detection` (bool): Enable API endpoint detection
- `graphql_enabled` (bool): Enable GraphQL detection
- `openapi_enabled` (bool): Enable OpenAPI detection

**[OUTPUT]**
- `export_format` (str): Export format (json, csv, xml)
- `export_dir` (str): Export directory path
- `include_payloads` (bool): Include test payloads in export
- `confidence_threshold` (float): Minimum confidence for export

**[SECURITY]**
- `verify_ssl` (bool): Verify SSL certificates
- `max_response_size` (int): Maximum response size in bytes
- `follow_redirects` (bool): Follow HTTP redirects

## Logging System

### LoggerManager

Professional logging system with dual output and configurable formatting.

```python
class LoggerManager:
    def __init__(self, log_level='INFO', log_file=None, console_output=True):
        """Initialize logger manager
        
        Args:
            log_level (str): Logging level
            log_file (str, optional): Log file path
            console_output (bool): Enable console output
        """
```

#### Methods

##### info(message, **kwargs)

Log information message.

```python
def info(self, message, **kwargs):
    """Log information message
    
    Args:
        message (str): Log message
        **kwargs: Additional context fields
    """
```

##### warning(message, **kwargs)

Log warning message.

```python
def warning(self, message, **kwargs):
    """Log warning message
    
    Args:
        message (str): Log message
        **kwargs: Additional context fields
    """
```

##### error(message, **kwargs)

Log error message.

```python
def error(self, message, **kwargs):
    """Log error message
    
    Args:
        message (str): Log message
        **kwargs: Additional context fields
    """
```

##### debug(message, **kwargs)

Log debug message.

```python
def debug(self, message, **kwargs):
    """Log debug message
    
    Args:
        message (str): Log message
        **kwargs: Additional context fields
    """
```

##### set_level(level)

Set logging level.

```python
def set_level(self, level):
    """Set logging level
    
    Args:
        level (str): Logging level (DEBUG, INFO, WARNING, ERROR)
    """
```

#### Log Format

Logs include timestamp, level, module, and structured fields:

```
2025-11-26 21:40:19 INFO [enhanced_ihunt_v2] Scan started: mode=compliance url=http://testphp.vulnweb.com
2025-11-26 21:40:19 DEBUG [enhanced_ihunt_v2] Static discovery: analyzing 15 input elements
2025-11-26 21:40:20 INFO [enhanced_ihunt_v2] Found 2 high-confidence inputs: searchFor, goButton
```

## Input Discovery

### InputDiscovery

Handles input element discovery and analysis across 7 visibility states.

```python
class InputDiscovery:
    def __init__(self, config_manager):
        """Initialize input discovery
        
        Args:
            config_manager (ConfigManager): Configuration manager instance
        """
```

#### Methods

##### discover_inputs(url)

Discover all input elements on the target URL.

```python
def discover_inputs(self, url):
    """Discover input elements
    
    Args:
        url (str): Target URL
        
    Returns:
        list: Discovered input elements
        
    Raises:
        ConnectionError: Unable to fetch URL
    """
```

##### analyze_visibility(element)

Analyze the visibility state of an input element.

```python
def analyze_visibility(self, element):
    """Analyze input element visibility
    
    Args:
        element: HTML element object
        
    Returns:
        dict: Visibility analysis results
    """
```

##### extract_parameters(html_content)

Extract input parameters from HTML content.

```python
def extract_parameters(self, html_content):
    """Extract input parameters from HTML
    
    Args:
        html_content (str): HTML content to analyze
        
    Returns:
        list: Extracted parameters
    """
```

#### Visibility States

The tool detects 7 distinct visibility states:

1. **type_hidden**: `type="hidden"` inputs
2. **css_hidden**: CSS hidden elements
3. **off_screen**: Elements positioned off-screen
4. **dimension_hidden**: Zero-dimension elements
5. **opacity_hidden**: Zero-opacity elements
6. **nested_hidden**: Nested/hidden elements
7. **visible**: Fully visible elements

#### Return Format

```python
{
    'name': 'input_name',
    'type': 'text|password|email|url|hidden|checkbox|radio',
    'visibility': 'visible|hidden|css_hidden|off_screen|dimension_hidden|opacity_hidden|nested_hidden',
    'location': 'header|body|footer|modal',
    'form_context': {
        'form_id': 'form_id',
        'action': '/submit',
        'method': 'GET|POST'
    },
    'attributes': {
        'required': False,
        'autocomplete': 'on',
        'placeholder': 'Enter value'
    }
}
```

## API Discovery

### APIDiscovery

Discovers and analyzes API endpoints including GraphQL, OpenAPI, and REST APIs.

```python
class APIDiscovery:
    def __init__(self, config_manager):
        """Initialize API discovery
        
        Args:
            config_manager (ConfigManager): Configuration manager instance
        """
```

#### Methods

##### discover_apis(url)

Discover API endpoints on the target.

```python
def discover_apis(self, url):
    """Discover API endpoints
    
    Args:
        url (str): Target URL
        
    Returns:
        list: Discovered API endpoints
        
    Raises:
        ConnectionError: Unable to connect to target
    """
```

##### test_graphql_endpoint(url)

Test GraphQL endpoint for vulnerabilities.

```python
def test_graphql_endpoint(self, url):
    """Test GraphQL endpoint
    
    Args:
        url (str): GraphQL endpoint URL
        
    Returns:
        dict: Test results
    """
```

##### analyze_openapi_spec(spec_url)

Analyze OpenAPI specification.

```python
def analyze_openapi_spec(self, spec_url):
    """Analyze OpenAPI specification
    
    Args:
        spec_url (str): OpenAPI specification URL
        
    Returns:
        dict: Analysis results
    """
```

##### detect_frameworks(html_content)

Detect JavaScript frameworks in the page.

```python
def detect_frameworks(self, html_content):
    """Detect JavaScript frameworks
    
    Args:
        html_content (str): HTML content to analyze
        
    Returns:
        list: Detected frameworks
    """
```

#### API Types

**GraphQL**
- Endpoint discovery
- Schema introspection
- Security testing
- Query complexity analysis

**OpenAPI/Swagger**
- Specification parsing
- Endpoint analysis
- Parameter validation
- Security assessment

**REST API**
- Endpoint enumeration
- HTTP method testing
- Authentication analysis
- Rate limiting detection

#### Return Format

```python
{
    'type': 'graphql|openapi|rest',
    'url': 'https://api.example.com/graphql',
    'status': 'active|inactive|error',
    'authentication': {
        'required': True,
        'methods': ['bearer', 'api_key']
    },
    'endpoints': [
        {
            'path': '/users',
            'methods': ['GET', 'POST'],
            'parameters': ['id', 'limit'],
            'security': ['auth_required']
        }
    ],
    'vulnerabilities': ['missing_auth', 'sql_injection'],
    'confidence': 0.95
}
```

## Configuration Options

### Complete Configuration Example

```ini
[DEFAULT]
# Rate limiting - seconds between requests
rate_limit = 0.5
max_requests_per_minute = 120

# Timeouts - connection and request timeouts
request_timeout = 30
connection_timeout = 10

# Retry configuration
max_retries = 3
backoff_factor = 1.0

# Logging
log_level = INFO
log_file = ihunt.log

# HTTP settings
user_agent = Enhanced-iHunt/2.0 (Security Testing Tool)

[DISCOVERY]
# Discovery settings
static_payloads = true
brute_force_depth = 3
common_parameters = search,q,query,id,user,email,page

# API discovery
api_detection = true
graphql_enabled = true
openapi_enabled = true

[OUTPUT]
# Export settings
export_format = json
export_dir = exports/
include_payloads = true
confidence_threshold = 0.7

[SECURITY]
# Security settings
verify_ssl = true
max_response_size = 10485760
follow_redirects = false
```

### Scope Configuration Example

```json
{
  "scope": [
    {
      "name": "Production Targets",
      "domains": [
        "*.example.com",
        "api.example.com"
      ],
      "description": "Production systems",
      "authorization": {
        "type": "bug_bounty",
        "program": "Security Program",
        "valid_until": "2025-12-31"
      }
    }
  ],
  "exclusions": [
    {
      "domains": ["admin.example.com"],
      "reason": "Administrative interface"
    }
  ],
  "rate_limits": {
    "requests_per_second": 2,
    "requests_per_minute": 120,
    "burst_allowance": 10
  }
}
```

## Error Handling

### Exception Types

**ConfigError**
Configuration-related errors.

```python
class ConfigError(Exception):
    """Configuration error"""
```

**AuthorizationError**
Scope authorization errors.

```python
class AuthorizationError(Exception):
    """Authorization error"""
```

**ConnectionError**
Network connection errors.

```python
class ConnectionError(Exception):
    """Connection error"""
```

**ScanError**
Scan execution errors.

```python
class ScanError(Exception):
    """Scan execution error"""
```

## Usage Examples

### Basic Usage

```python
from enhanced_ihunt_v2 import EnhancedIHunt

# Initialize scanner
scanner = EnhancedIHunt()

# Configure scan
config = {
    'url': 'https://example.com',
    'mode': 'on-the-go',
    'rate_limit': 1.0,
    'timeout': 30
}

# Execute scan
results = scanner.scan(config)

# Process results
for result in results:
    if result['confidence'] > 0.8:
        print(f"High confidence: {result['name']} ({result['type']})")
```

### Compliance Mode

```python
# Initialize with scope file
scanner = EnhancedIHunt(scope_file='scope.json')

# Compliance mode configuration
config = {
    'url': 'https://api.example.com',
    'mode': 'compliance',
    'api_discovery': True,
    'export_results': True,
    'export_format': 'json'
}

results = scanner.scan(config)
```

### Custom Configuration

```python
from enhanced_ihunt_v2 import ConfigManager

# Custom configuration
config_manager = ConfigManager()
config_manager.set('DEFAULT', 'rate_limit', 2.0)
config_manager.set('DISCOVERY', 'api_detection', True)
config_manager.save()

# Use in scanner
scanner = EnhancedIHunt(config_file='custom_config.ini')
```

This API documentation provides comprehensive coverage of Enhanced iHunt v2.0's capabilities and configuration options.