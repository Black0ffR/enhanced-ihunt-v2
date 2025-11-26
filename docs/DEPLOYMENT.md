# Deployment Guide

## Enhanced iHunt v2.0 Deployment Documentation

This guide covers deployment options, requirements, and best practices for Enhanced iHunt v2.0 in various environments.

## Table of Contents

- [Requirements](#requirements)
- [Installation Methods](#installation-methods)
- [Configuration](#configuration)
- [Environment Setup](#environment-setup)
- [Docker Deployment](#docker-deployment)
- [Production Deployment](#production-deployment)
- [Monitoring and Logging](#monitoring-and-logging)
- [Security Considerations](#security-considerations)

## Requirements

### System Requirements

- **Python**: 3.8 or higher
- **Memory**: Minimum 512MB RAM, recommended 1GB+
- **Storage**: 100MB for installation, additional space for logs and exports
- **Network**: Internet access for dependency installation and target scanning

### Supported Platforms

- **Linux**: Ubuntu 18.04+, CentOS 7+, Debian 9+
- **macOS**: 10.14+ (Mojave)
- **Windows**: 10+ with Python 3.8+

### Python Dependencies

```bash
requests>=2.31.0      # HTTP client
beautifulsoup4>=4.12.0 # HTML parsing
urllib3>=2.0.0         # HTTP connection pooling
python-dotenv>=1.0.0   # Environment variables
lxml>=4.9.0            # XML/HTML parsing
colorama>=0.4.6        # Terminal colors
pyyaml>=6.0            # YAML configuration
werkzeug>=2.3.0        # WSGI utilities
```

## Installation Methods

### Method 1: From Source

```bash
# Clone repository
git clone https://github.com/Black0ffR/enhanced-ihunt-v2.git
cd enhanced-ihunt-v2

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

### Method 2: Using pip (when published)

```bash
# Install from PyPI (when available)
pip install enhanced-ihunt-v2

# Or install from Git
pip install git+https://github.com/Black0ffR/enhanced-ihunt-v2.git
```

### Method 3: Using pipenv

```bash
# Install with pipenv
pipenv install --python 3.9

# Activate environment
pipenv shell

# Run tool
enhanced-ihunt --url https://example.com --mode on-the-go
```

### Method 4: Using conda

```bash
# Create conda environment
conda create -n enhanced-ihunt python=3.9
conda activate enhanced-ihunt

# Install dependencies
conda install requests beautifulsoup4 lxml colorama pyyaml

# Install tool
pip install enhanced-ihunt-v2
```

## Configuration

### Initial Configuration

```bash
# Create configuration directory
mkdir -p ~/.ihunt

# Copy example configuration
cp config/config.ini ~/.ihunt/config.ini

# Edit configuration
nano ~/.ihunt/config.ini
```

### Configuration File Structure

```ini
[DEFAULT]
# Rate limiting - seconds between requests
rate_limit = 0.5

# Timeouts
request_timeout = 30
connection_timeout = 10

# Retry configuration
max_retries = 3
backoff_factor = 1.0

# Logging
log_level = INFO
log_file = ihunt.log

[DISCOVERY]
# Discovery settings
static_payloads = true
brute_force_depth = 3
api_detection = true
graphql_enabled = true
openapi_enabled = true

[OUTPUT]
# Export settings
export_format = json
export_dir = exports/
include_payloads = true
confidence_threshold = 0.7
```

### Scope Configuration

```bash
# Create scope file
cp config/scope.json.example ~/.ihunt/scope.json

# Edit scope file
nano ~/.ihunt/scope.json
```

## Environment Setup

### Development Environment

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/

# Run code quality checks
flake8 enhanced_ihunt_v2.py
black --check enhanced_ihunt_v2.py
mypy enhanced_ihunt_v2.py

# Install pre-commit hooks (optional)
pip install pre-commit
pre-commit install
```

### Testing Environment

```bash
# Create test configuration
cat > test_config.ini << EOF
[DEFAULT]
rate_limit = 1.0
request_timeout = 15
log_level = DEBUG

[DISCOVERY]
static_payloads = true
api_detection = false

[OUTPUT]
export_format = json
export_dir = test_exports/
EOF

# Run test scan
python enhanced_ihunt_v2.py \
    --url http://testphp.vulnweb.com \
    --mode on-the-go \
    --config-file test_config.ini
```

### Staging Environment

```bash
# Create staging configuration
cat > staging_config.ini << EOF
[DEFAULT]
rate_limit = 0.8
request_timeout = 45
max_retries = 3

[DISCOVERY]
static_payloads = true
brute_force_depth = 2
api_detection = true
graphql_enabled = true
openapi_enabled = true

[SECURITY]
verify_ssl = true
max_response_size = 10485760

[OUTPUT]
export_format = json
export_dir = /var/log/ihunt/staging/
include_payloads = true
confidence_threshold = 0.8
EOF

# Set up logging directory
sudo mkdir -p /var/log/ihunt/staging
sudo chown $USER:$USER /var/log/ihunt/staging
```

## Docker Deployment

### Dockerfile

```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directories
RUN mkdir -p config logs exports

# Set permissions
RUN chmod +x enhanced_ihunt_v2.py

# Create non-root user
RUN useradd -m -u 1000 ihunt
RUN chown -R ihunt:ihunt /app
USER ihunt

# Default command
CMD ["python", "enhanced_ihunt_v2.py", "--help"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  enhanced-ihunt:
    build: .
    container_name: enhanced-ihunt-v2
    volumes:
      - ./config:/app/config:ro
      - ./exports:/app/exports
      - ./logs:/app/logs
      - ~/.ihunt:/home/ihunt/.ihunt:ro
    environment:
      - PYTHONPATH=/app
      - IHUNT_CONFIG=/app/config/config.ini
    command: >
      python enhanced_ihunt_v2.py
      --url http://testphp.vulnweb.com
      --mode on-the-go
      --config-file /app/config/config.ini
    networks:
      - ihunt-network
    restart: unless-stopped

volumes:
  config:
  exports:
  logs:

networks:
  ihunt-network:
    driver: bridge
```

### Multi-stage Dockerfile (Production)

```dockerfile
# Build stage
FROM python:3.11-slim as builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Production stage
FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy Python packages from builder
COPY --from=builder /root/.local /home/ihunt/.local

# Copy application
COPY . .

# Create directories and set permissions
RUN mkdir -p config logs exports
RUN chmod +x enhanced_ihunt_v2.py

# Create non-root user
RUN useradd -m -u 1000 ihunt
RUN chown -R ihunt:ihunt /app

# Add to PATH
ENV PATH=/home/ihunt/.local/bin:$PATH

USER ihunt

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "print('Health check passed')" || exit 1

CMD ["python", "enhanced_ihunt_v2.py", "--help"]
```

### Docker Build and Run

```bash
# Build image
docker build -t enhanced-ihunt-v2:latest .

# Run with default configuration
docker run --rm enhanced-ihunt-v2:latest

# Run with custom configuration
docker run --rm \
    -v $(pwd)/config:/app/config:ro \
    -v $(pwd)/exports:/app/exports \
    enhanced-ihunt-v2:latest \
    python enhanced_ihunt_v2.py \
        --url http://testphp.vulnweb.com \
        --mode compliance \
        --config-file /app/config/config.ini

# Run using docker-compose
docker-compose up -d
```

## Production Deployment

### Systemd Service (Linux)

```ini
# /etc/systemd/system/enhanced-ihunt.service
[Unit]
Description=Enhanced iHunt v2.0 Security Scanner
After=network.target

[Service]
Type=simple
User=ihunt
Group=ihunt
WorkingDirectory=/opt/enhanced-ihunt-v2
Environment=PYTHONPATH=/opt/enhanced-ihunt-v2
Environment=IHUNT_CONFIG=/opt/enhanced-ihunt-v2/config/config.ini
ExecStart=/opt/enhanced-ihunt-v2/venv/bin/python enhanced_ihunt_v2.py
Restart=always
RestartSec=10

# Security settings
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/enhanced-ihunt-v2/logs /opt/enhanced-ihunt-v2/exports

[Install]
WantedBy=multi-user.target
```

### Installation Script

```bash
#!/bin/bash
# install_production.sh

set -e

# Variables
APP_DIR="/opt/enhanced-ihunt-v2"
USER="ihunt"
PYTHON_VERSION="3.11"

echo "Installing Enhanced iHunt v2.0 to production..."

# Create application directory
sudo mkdir -p $APP_DIR
sudo chown $USER:$USER $APP_DIR

# Copy application files
cp -r enhanced-ihunt-v2/* $APP_DIR/
cd $APP_DIR

# Create virtual environment
python$PYTHON_VERSION -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .

# Create directories
mkdir -p logs exports config

# Set up configuration
cp config/config.ini.example config/config.ini

# Set permissions
chmod +x enhanced_ihunt_v2.py
chmod 644 config/config.ini

# Create systemd service
sudo cp enhanced-ihunt.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable enhanced-ihunt

echo "Installation completed!"
echo "Service status: sudo systemctl status enhanced-ihunt"
echo "Configuration: $APP_DIR/config/config.ini"
```

### Reverse Proxy Setup (Nginx)

```nginx
# /etc/nginx/sites-available/enhanced-ihunt
server {
    listen 80;
    server_name scan.yourdomain.com;

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # API proxy (if needed)
    location /api/ {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Web interface (if implemented)
    location / {
        root /opt/enhanced-ihunt-v2/web;
        try_files $uri $uri/ =404;
    }
}
```

## Monitoring and Logging

### Log Rotation

```bash
# /etc/logrotate.d/enhanced-ihunt
/opt/enhanced-ihunt-v2/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 0644 ihunt ihunt
    postrotate
        systemctl reload enhanced-ihunt
    endscript
}
```

### Monitoring Script

```python
#!/usr/bin/env python3
# monitor.py

import psutil
import logging
import time
from pathlib import Path

def check_system_health():
    """Check system health metrics"""
    checks = {
        'cpu_percent': psutil.cpu_percent(interval=1),
        'memory_percent': psutil.virtual_memory().percent,
        'disk_usage': psutil.disk_usage('/').percent,
        'process_count': len(psutil.pids())
    }
    
    # Log health metrics
    logging.info(f"System health: {checks}")
    
    # Alert on high usage
    if checks['cpu_percent'] > 80:
        logging.warning(f"High CPU usage: {checks['cpu_percent']}%")
    
    if checks['memory_percent'] > 85:
        logging.warning(f"High memory usage: {checks['memory_percent']}%")
    
    return checks

def check_application_status():
    """Check application status"""
    app_dir = Path('/opt/enhanced-ihunt-v2')
    
    checks = {
        'config_exists': (app_dir / 'config' / 'config.ini').exists(),
        'logs_writable': (app_dir / 'logs').is_dir() and os.access(app_dir / 'logs', os.W_OK),
        'exports_writable': (app_dir / 'exports').is_dir() and os.access(app_dir / 'exports', os.W_OK)
    }
    
    logging.info(f"Application status: {checks}")
    return checks

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    
    while True:
        health = check_system_health()
        status = check_application_status()
        time.sleep(60)  # Check every minute
```

## Security Considerations

### File Permissions

```bash
# Set appropriate permissions
chmod 755 /opt/enhanced-ihunt-v2
chmod 644 /opt/enhanced-ihunt-v2/config/*.ini
chmod 755 /opt/enhanced-ihunt-v2/enhanced_ihunt_v2.py
chmod 750 /opt/enhanced-ihunt-v2/logs /opt/enhanced-ihunt-v2/exports
```

### Firewall Configuration

```bash
# Allow only necessary ports
sudo ufw allow 22    # SSH
sudo ufw allow 80    # HTTP
sudo ufw allow 443   # HTTPS
sudo ufw enable
```

### SELinux Configuration (RHEL/CentOS)

```bash
# Set SELinux contexts
sudo setsebool -P httpd_can_network_connect 1
sudo setsebool -P httpd_can_network_relay 1

# Set file contexts
sudo semanage fcontext -a -t httpd_exec_t "/opt/enhanced-ihunt-v2(/.*)?"
sudo restorecon -Rv /opt/enhanced-ihunt-v2
```

### SSL/TLS Configuration

```bash
# Generate self-signed certificate for testing
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365 -nodes

# Production certificate setup
sudo cp cert.pem /etc/ssl/certs/enhanced-ihunt.crt
sudo cp key.pem /etc/ssl/private/enhanced-ihunt.key
sudo chmod 600 /etc/ssl/private/enhanced-ihunt.key
```

### Backup Strategy

```bash
#!/bin/bash
# backup.sh

BACKUP_DIR="/backup/enhanced-ihunt"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR/$DATE

# Backup configuration
cp -r /opt/enhanced-ihunt-v2/config $BACKUP_DIR/$DATE/

# Backup logs (if needed)
cp -r /opt/enhanced-ihunt-v2/logs $BACKUP_DIR/$DATE/

# Backup exports (recent)
find /opt/enhanced-ihunt-v2/exports -name "*.json" -mtime -7 -exec cp {} $BACKUP_DIR/$DATE/exports/ \;

# Compress backup
tar -czf $BACKUP_DIR/enhanced-ihunt-$DATE.tar.gz $BACKUP_DIR/$DATE
rm -rf $BACKUP_DIR/$DATE

# Keep only last 30 days of backups
find $BACKUP_DIR -name "enhanced-ihunt-*.tar.gz" -mtime +30 -delete
```

## Troubleshooting

### Common Issues

1. **Permission Errors**
   ```bash
   sudo chown -R ihunt:ihunt /opt/enhanced-ihunt-v2
   sudo chmod +x /opt/enhanced-ihunt-v2/enhanced_ihunt_v2.py
   ```

2. **Python Path Issues**
   ```bash
   export PYTHONPATH=/opt/enhanced-ihunt-v2:$PYTHONPATH
   ```

3. **Network Connectivity**
   ```bash
   # Test connectivity
   curl -I https://testphp.vulnweb.com
   
   # Check DNS resolution
   nslookup testphp.vulnweb.com
   ```

4. **Log Analysis**
   ```bash
   # View logs
   tail -f /opt/enhanced-ihunt-v2/logs/ihunt.log
   
   # Check service status
   systemctl status enhanced-ihunt
   
   # View systemd logs
   journalctl -u enhanced-ihunt -f
   ```

### Performance Tuning

```ini
# config.ini performance settings
[DEFAULT]
rate_limit = 0.3          # Faster scanning
request_timeout = 60      # Longer timeout
max_retries = 5           # More retries
backoff_factor = 0.5      # Faster retry backoff

[DISCOVERY]
brute_force_depth = 5     # Deeper brute force
api_detection = true      # Enable API discovery
graphql_enabled = true    # Enable GraphQL detection
openapi_enabled = true    # Enable OpenAPI detection
```

This deployment guide provides comprehensive coverage of deploying Enhanced iHunt v2.0 in various environments with security, monitoring, and performance considerations.