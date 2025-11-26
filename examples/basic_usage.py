#!/usr/bin/env python3
"""
Basic Usage Examples for Enhanced iHunt v2.0

This script demonstrates various ways to use the Enhanced iHunt v2.0 tool
for input discovery and security testing.
"""

import sys
import os

# Add the parent directory to the path to import the main module
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from enhanced_ihunt_v2 import EnhancedIHunt
except ImportError:
    print("Warning: Enhanced iHunt module not found. Please ensure it's in the same directory.")
    sys.exit(1)


def example_basic_usage():
    """Example 1: Basic on-the-go mode usage"""
    print("Example 1: Basic On-the-Go Mode")
    print("-" * 40)
    
    # Initialize the tool
    scanner = EnhancedIHunt()
    
    # Configure for basic scan
    config = {
        'url': 'http://testphp.vulnweb.com',
        'mode': 'on-the-go',
        'rate_limit': 1.0,  # 1 second between requests
        'timeout': 30,
        'max_retries': 2
    }
    
    print(f"Target: {config['url']}")
    print(f"Mode: {config['mode']}")
    print(f"Rate Limit: {config['rate_limit']} seconds")
    print()
    
    # Run the scan
    try:
        results = scanner.scan(config)
        print(f"Scan completed. Found {len(results)} inputs.")
        
        # Display summary
        high_confidence = [r for r in results if r.get('confidence', 0) > 0.8]
        print(f"High confidence inputs: {len(high_confidence)}")
        
        for result in high_confidence[:5]:  # Show top 5
            print(f"  - {result.get('name', 'Unknown')}: {result.get('type', 'Unknown')}")
            
    except Exception as e:
        print(f"Error during scan: {e}")
    
    print()


def example_compliance_mode():
    """Example 2: Compliance mode with scope validation"""
    print("Example 2: Compliance Mode with Scope Validation")
    print("-" * 50)
    
    scanner = EnhancedIHunt()
    
    # Configuration for compliance mode
    config = {
        'url': 'http://testphp.vulnweb.com',
        'mode': 'compliance',
        'scope_file': 'config/scope.json.example',
        'config_file': 'config/config.ini',
        'rate_limit': 0.5,
        'timeout': 45,
        'max_retries': 3,
        'export_results': True,
        'export_format': 'json'
    }
    
    print(f"Target: {config['url']}")
    print(f"Mode: {config['mode']}")
    print(f"Scope File: {config['scope_file']}")
    print(f"Export Results: {config['export_results']}")
    print()
    
    try:
        results = scanner.scan(config)
        print(f"Compliance scan completed.")
        print(f"Total inputs discovered: {len(results)}")
        
        # Check for API endpoints
        api_endpoints = [r for r in results if r.get('type') in ['graphql', 'openapi']]
        print(f"API endpoints found: {len(api_endpoints)}")
        
        # Export summary
        if config['export_results']:
            print("Results exported to JSON format.")
            
    except Exception as e:
        print(f"Error during compliance scan: {e}")
    
    print()


def example_custom_payloads():
    """Example 3: Custom payload testing"""
    print("Example 3: Custom Payload Testing")
    print("-" * 35)
    
    scanner = EnhancedIHunt()
    
    # Custom payload configuration
    custom_payloads = [
        "<script>alert('XSS')</script>",
        "'; DROP TABLE users; --",
        "{{7*7}}",
        "${7*7}",
        "<%=7*7%>",
        "```bash\nwhoami\n```"
    ]
    
    config = {
        'url': 'http://testphp.vulnweb.com',
        'mode': 'on-the-go',
        'custom_payloads': custom_payloads,
        'payload_types': ['xss', 'sqli', 'ssti', 'command_injection'],
        'rate_limit': 2.0,  # Slower for custom testing
        'timeout': 60
    }
    
    print(f"Target: {config['url']}")
    print(f"Custom payloads: {len(custom_payloads)}")
    print(f"Payload types: {', '.join(config['payload_types'])}")
    print()
    
    try:
        results = scanner.scan(config)
        print(f"Custom payload scan completed.")
        
        # Show payload-specific results
        payload_results = []
        for result in results:
            if result.get('payloads_tested'):
                payload_results.append(result)
        
        print(f"Inputs tested with custom payloads: {len(payload_results)}")
        
    except Exception as e:
        print(f"Error during custom payload scan: {e}")
    
    print()


def example_framework_specific():
    """Example 4: Framework-specific testing"""
    print("Example 4: Framework-Specific Testing")
    print("-" * 40)
    
    scanner = EnhancedIHunt()
    
    # Framework-specific configuration
    config = {
        'url': 'http://testphp.vulnweb.com',
        'mode': 'compliance',
        'framework_detection': True,
        'react_specific': True,
        'vue_specific': True,
        'angular_specific': True,
        'rate_limit': 1.0,
        'timeout': 45
    }
    
    print(f"Target: {config['url']}")
    print(f"Framework Detection: {config['framework_detection']}")
    print(f"React Testing: {config['react_specific']}")
    print(f"Vue Testing: {config['vue_specific']}")
    print(f"Angular Testing: {config['angular_specific']}")
    print()
    
    try:
        results = scanner.scan(config)
        print(f"Framework-specific scan completed.")
        
        # Show framework detection results
        frameworks_found = set()
        for result in results:
            if result.get('frameworks'):
                frameworks_found.update(result['frameworks'])
        
        print(f"Frameworks detected: {', '.join(frameworks_found) if frameworks_found else 'None'}")
        
    except Exception as e:
        print(f"Error during framework-specific scan: {e}")
    
    print()


def example_api_discovery():
    """Example 5: API endpoint discovery"""
    print("Example 5: API Endpoint Discovery")
    print("-" * 35)
    
    scanner = EnhancedIHunt()
    
    # API discovery configuration
    config = {
        'url': 'http://testphp.vulnweb.com',
        'mode': 'compliance',
        'api_discovery': True,
        'graphql_detection': True,
        'openapi_detection': True,
        'rest_api_detection': True,
        'rate_limit': 0.5,
        'timeout': 60
    }
    
    print(f"Target: {config['url']}")
    print(f"API Discovery: {config['api_discovery']}")
    print(f"GraphQL Detection: {config['graphql_detection']}")
    print(f"OpenAPI Detection: {config['openapi_detection']}")
    print(f"REST API Detection: {config['rest_api_detection']}")
    print()
    
    try:
        results = scanner.scan(config)
        print(f"API discovery completed.")
        
        # Show API-specific results
        api_results = []
        for result in results:
            if result.get('api_type'):
                api_results.append(result)
        
        print(f"API endpoints discovered: {len(api_results)}")
        
        # Show types of APIs found
        api_types = set()
        for result in api_results:
            api_types.add(result.get('api_type', 'unknown'))
        
        print(f"API types: {', '.join(api_types)}")
        
    except Exception as e:
        print(f"Error during API discovery: {e}")
    
    print()


def main():
    """Main function to run all examples"""
    print("Enhanced iHunt v2.0 - Usage Examples")
    print("=" * 50)
    print()
    
    # Check if target URL is provided
    if len(sys.argv) > 1:
        target_url = sys.argv[1]
    else:
        target_url = 'http://testphp.vulnweb.com'
        print(f"Using default target: {target_url}")
        print("Run with: python basic_usage.py <target_url>")
        print()
    
    # Update all examples with the target URL
    examples = [
        example_basic_usage,
        example_compliance_mode,
        example_custom_payloads,
        example_framework_specific,
        example_api_discovery
    ]
    
    for i, example_func in enumerate(examples, 1):
        try:
            example_func()
        except KeyboardInterrupt:
            print("\nScan interrupted by user.")
            break
        except Exception as e:
            print(f"Error in example {i}: {e}")
            continue
    
    print("All examples completed!")
    print("\nFor more information, see:")
    print("- README.md for general usage")
    print("- docs/API_DOCUMENTATION.md for detailed API reference")
    print("- docs/DEPLOYMENT.md for deployment instructions")


if __name__ == '__main__':
    main()