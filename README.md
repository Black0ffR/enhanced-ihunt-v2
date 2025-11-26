# Enhanced iHunt v2.0

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Security](https://img.shields.io/badge/Security-Ethical%20Use%20Only-red.svg)](./SECURITY.md)

**Enterprise-grade input discovery and security testing tool designed for authorized security testing.**

## ⚠️ Important Disclaimer

**This tool is designed exclusively for security professionals conducting authorized testing on systems they own or have explicit permission to test. Unauthorized use against systems you do not own is illegal and unethical.**

## Features

- **Dual-Mode Operation**: On-the-go (fast) and Compliance (comprehensive) modes
- **Advanced Discovery**: 7-state visibility detection and framework identification
- **API Security**: GraphQL and OpenAPI endpoint discovery
- **Enterprise Features**: Configuration management, logging, retry mechanisms
- **Export Capabilities**: JSON export with confidence scoring and attack payloads

## Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/Black0ffR/enhanced-ihunt-v2.git
cd enhanced-ihunt-v2

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```python
# On-the-go mode (fast discovery)
python enhanced_ihunt_v2.py --url http://testphp.vulnweb.com --mode on-the-go

# Compliance mode (comprehensive discovery)
python enhanced_ihunt_v2.py --url http://testphp.vulnweb.com --mode compliance --scope-file scope.json
```

### Advanced Configuration

```python
# Custom configuration
python enhanced_ihunt_v2.py \
    --url https://target.com \
    --mode compliance \
    --scope-file config/scope.json \
    --config-file config/config.ini \
    --rate-limit 0.3 \
    --timeout 45
```

## Architecture

### Dual-Mode Design

**On-the-Go Mode** (3-phase discovery):
- Static payload analysis
- Parameter enumeration  
- Basic vulnerability detection

**Compliance Mode** (4-phase discovery):
- All on-the-go phases
- API endpoint discovery (GraphQL, OpenAPI)
- Comprehensive payload generation
- Authorization validation via scope.json

### Core Components

- **ConfigManager**: Enterprise configuration management
- **LoggerManager**: Professional logging with dual output
- **RetryHandler**: Robust HTTP connection handling
- **InputDiscovery**: 7-state visibility detection
- **PayloadGenerator**: Context-aware attack vectors
- **APIDiscovery**: Framework and endpoint identification

## Documentation

- [API Documentation](./docs/API_DOCUMENTATION.md)
- [Deployment Guide](./docs/DEPLOYMENT.md)
- [Contributing Guidelines](./docs/CONTRIBUTING.md)
- [Security Policy](./SECURITY.md)

## Testing

### Run Unit Tests
```bash
python -m pytest tests/ -v
```

### Test Coverage
```bash
python -m pytest tests/ --cov=enhanced_ihunt_v2 --cov-report=html
```

## Examples

Check the `examples/` directory for:
- Basic usage patterns
- API discovery configurations
- Integration examples
- Custom payload testing

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For bug reports and feature requests, please use the [GitHub Issues](https://github.com/Black0ffR/enhanced-ihunt-v2/issues) page.

## Contributing

Please read [CONTRIBUTING.md](./docs/CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

## Security

For security-related issues, please review our [Security Policy](./SECURITY.md) and follow responsible disclosure practices.# enhanced-ihunt-v2
