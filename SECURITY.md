# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 2.0.x   | :white_check_mark: |
| 1.x.x   | :x:                |

## Reporting Security Issues

**DO NOT** create public issues for security vulnerabilities.

Please report security issues by:
1. Email: indepthclues@gmail.com
2. Private Security Advisory on GitHub
3. Timeline: 30-day disclosure policy

### What to Include
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if available)

### Response Timeline
- **Initial Response**: 48 hours
- **Assessment**: 7 days
- **Fix Deployment**: 30 days (if accepted)
- **Public Disclosure**: 30 days after notification

## Responsible Use

This tool is designed exclusively for:

✅ **Authorized Security Testing**
- Systems you own or manage
- Bug bounty programs with explicit permission
- Professional penetration testing engagements
- Educational purposes in controlled environments

✅ **Compliant Usage**
- Adhering to scope.json restrictions
- Respecting rate limiting settings
- Following legal frameworks (GDPR, CCPA, etc.)

❌ **Prohibited Activities**
- Testing systems without explicit permission
- Violating terms of service
- Disrupting target systems
- Data exfiltration beyond authorized scope
- Commercial use without proper licensing

## Security Features

### Built-in Protections
- Rate limiting to prevent target system overload
- Scope validation for compliance mode
- Secure logging with configurable verbosity
- Input sanitization and validation
- Secure defaults for all configurations

### Privacy Considerations
- No data transmission to external services
- Local configuration and logging
- Optional export functionality with user control
- Configurable data retention policies

## Software Dependencies

This tool uses the following dependencies that are monitored for security:

- **requests**: HTTP library with proven security track record
- **beautifulsoup4**: HTML/XML parsing
- **urllib3**: HTTP client with security updates
- **lxml**: XML/HTML processing

Regular security audits are conducted using:
- `safety` for dependency vulnerability scanning
- `bandit` for static code analysis
- GitHub Security Advisories

## Compliance and Legal

### Applicable Standards
- OWASP Testing Guide principles
- NIST Cybersecurity Framework
- ISO 27001 information security management

### Legal Compliance
- GDPR compliance for EU data
- CCPA compliance for California data
- SOC 2 Type II alignment for enterprise use

## Security Contact

For security-related questions or concerns:

**Security Team**: indepthclues@gmail.com  
**PGP Key**: Available upon request  
**Security Advisories**: GitHub Security Advisories page

## Vulnerability Disclosure Program

### Scope
- Enhanced iHunt v2.0 codebase
- Configuration management
- Network communication
- Data handling and storage

### Out of Scope
- Social engineering attacks
- Physical security
- Third-party integrations
- Targets not covered by scope.json

### Rewards
- Bug bounty program (details in SECURITY_BOUNTY.md)
- Public recognition for valid findings
- Security Hall of Fame inclusion

Thank you for helping keep Enhanced iHunt v2.0 secure!