#!/usr/bin/env python3
"""
API Discovery Examples for Enhanced iHunt v2.0

This script demonstrates advanced API discovery capabilities including
GraphQL, OpenAPI, REST API detection, and security testing.
"""

import sys
import os
import json

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from enhanced_ihunt_v2 import APIDiscovery, ConfigManager
except ImportError:
    print("Warning: Enhanced iHunt module not found.")
    sys.exit(1)


def example_graphql_discovery():
    """Example 1: GraphQL endpoint discovery and testing"""
    print("Example 1: GraphQL Discovery and Testing")
    print("-" * 45)
    
    config_manager = ConfigManager()
    api_discovery = APIDiscovery(config_manager)
    
    # GraphQL-specific configuration
    graphql_endpoints = [
        '/graphql',
        '/api/graphql',
        '/v1/graphql',
        '/graphQL',
        '/gql'
    ]
    
    print("Testing GraphQL endpoints:")
    for endpoint in graphql_endpoints:
        print(f"  - {endpoint}")
    print()
    
    # Mock GraphQL introspection query
    introspection_query = '''
    {
      __schema {
        queryType { name }
        mutationType { name }
        subscriptionType { name }
        types {
          ...FullType
        }
        directives {
          name
          description
          locations
          args {
            ...InputValue
          }
        }
      }
    }
    
    fragment FullType on __Type {
      kind
      name
      description
      fields(includeDeprecated: true) {
        name
        description
        args {
          ...InputValue
        }
        type {
          ...TypeRef
        }
        isDeprecated
        deprecationReason
      }
      inputFields {
        ...InputValue
      }
      interfaces {
        ...TypeRef
      }
      enumValues(includeDeprecated: true) {
        name
        description
        isDeprecated
        deprecationReason
      }
      possibleTypes {
        ...TypeRef
      }
    }
    
    fragment InputValue on __InputValue {
      name
      description
      type { ...TypeRef }
      defaultValue
    }
    
    fragment TypeRef on __Type {
      kind
      name
      ofType {
        kind
        name
        ofType {
          kind
          name
          ofType {
            kind
            name
            ofType {
              kind
              name
              ofType {
                kind
                name
                ofType {
                  kind
                  name
                  ofType {
                    kind
                    name
                  }
                }
              }
            }
          }
        }
      }
    }
    '''
    
    print("GraphQL introspection query prepared.")
    print("This query would be used to discover the API schema.")
    print()
    
    # Test for common GraphQL vulnerabilities
    graphql_payloads = [
        # Basic introspection
        '{"query":"{ __schema { types { name } } }"}',
        
        # Field suggestion attack
        '{"query":"{ __typename }"}',
        
        # Introspection with depth limit bypass
        '{"query":"query { __schema { types { fields { name } } } }"}',
        
        # Batch requests
        '[{"query":"{ __typename }"},{"query":"{ __schema { types { name } } }"}]'
    ]
    
    print("GraphQL security payloads prepared:")
    for i, payload in enumerate(graphql_payloads, 1):
        print(f"  {i}. {payload[:50]}...")
    print()


def example_openapi_discovery():
    """Example 2: OpenAPI specification discovery"""
    print("Example 2: OpenAPI Specification Discovery")
    print("-" * 45)
    
    config_manager = ConfigManager()
    api_discovery = APIDiscovery(config_manager)
    
    # Common OpenAPI/Swagger endpoints
    openapi_endpoints = [
        '/swagger.json',
        '/api/docs/swagger.json',
        '/v1/api-docs',
        '/swagger.yaml',
        '/api/swagger-ui',
        '/docs',
        '/openapi.json',
        '/api/openapi.json',
        '/api/v2/docs'
    ]
    
    print("Testing OpenAPI endpoints:")
    for endpoint in openapi_endpoints:
        print(f"  - {endpoint}")
    print()
    
    # Mock OpenAPI specification structure
    mock_openapi_spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "Example API",
            "version": "1.0.0",
            "description": "An example API for demonstration"
        },
        "servers": [
            {"url": "https://api.example.com", "description": "Production server"}
        ],
        "paths": {
            "/users": {
                "get": {
                    "summary": "Get all users",
                    "parameters": [
                        {"name": "limit", "in": "query", "schema": {"type": "integer"}},
                        {"name": "offset", "in": "query", "schema": {"type": "integer"}}
                    ]
                },
                "post": {
                    "summary": "Create a new user",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "username": {"type": "string"},
                                        "email": {"type": "string", "format": "email"},
                                        "password": {"type": "string"}
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/users/{id}": {
                "get": {
                    "summary": "Get user by ID",
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}
                    ]
                },
                "delete": {
                    "summary": "Delete user",
                    "parameters": [
                        {"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}
                    ]
                }
            }
        }
    }
    
    print("Sample OpenAPI specification structure:")
    print(json.dumps(mock_openapi_spec, indent=2))
    print()
    
    # Security testing for OpenAPI
    print("OpenAPI security testing considerations:")
    print("  - Authentication requirements")
    print("  - Rate limiting")
    print("  - Input validation")
    print("  - Sensitive data exposure")
    print("  - Authorization bypass")
    print()


def example_rest_api_testing():
    """Example 3: REST API security testing"""
    print("Example 3: REST API Security Testing")
    print("-" * 40)
    
    config_manager = ConfigManager()
    api_discovery = APIDiscovery(config_manager)
    
    # Common REST API endpoints
    rest_endpoints = [
        '/api/v1/users',
        '/api/users',
        '/v1/api/users',
        '/api/v2/users',
        '/rest/users',
        '/users/api',
        '/api/public/users'
    ]
    
    print("Testing REST API endpoints:")
    for endpoint in rest_endpoints:
        print(f"  - {endpoint}")
    print()
    
    # REST API security tests
    security_tests = [
        {
            "name": "HTTP Method Testing",
            "methods": ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"],
            "description": "Test various HTTP methods to find supported operations"
        },
        {
            "name": "Parameter Pollution",
            "tests": [
                "username=admin&username=user",
                "id=1&id=2",
                "limit=10&limit=100"
            ],
            "description": "Test for parameter pollution vulnerabilities"
        },
        {
            "name": "SQL Injection",
            "payloads": [
                "' OR '1'='1",
                "'; DROP TABLE users; --",
                "1' UNION SELECT * FROM users--",
                "admin'--"
            ],
            "description": "Test for SQL injection vulnerabilities"
        },
        {
            "name": "NoSQL Injection",
            "payloads": [
                '{"$gt": ""}',
                '{"$ne": null}',
                '[$ne][password][$ne]=',
                '{"username": {"$ne": null}}'
            ],
            "description": "Test for NoSQL injection vulnerabilities"
        },
        {
            "name": "XSS in API Responses",
            "payloads": [
                '<script>alert("XSS")</script>',
                '"><script>alert("XSS")</script>',
                "javascript:alert('XSS')",
                '{{7*7}}'
            ],
            "description": "Test for reflected XSS in API responses"
        }
    ]
    
    print("REST API security tests:")
    for i, test in enumerate(security_tests, 1):
        print(f"{i}. {test['name']}")
        print(f"   Description: {test['description']}")
        if 'methods' in test:
            print(f"   Methods: {', '.join(test['methods'])}")
        if 'payloads' in test:
            print(f"   Payloads: {len(test['payloads'])} test cases")
        print()


def example_api_authentication():
    """Example 4: API authentication testing"""
    print("Example 4: API Authentication Testing")
    print("-" * 42)
    
    config_manager = ConfigManager()
    api_discovery = APIDiscovery(config_manager)
    
    # Authentication methods to test
    auth_methods = [
        {
            "type": "API Key",
            "headers": ["X-API-Key", "Authorization", "Api-Key"],
            "description": "Test for API key authentication"
        },
        {
            "type": "Bearer Token",
            "headers": ["Authorization"],
            "format": "Bearer <token>",
            "description": "Test for Bearer token authentication"
        },
        {
            "type": "Basic Auth",
            "headers": ["Authorization"],
            "format": "Basic <base64>",
            "description": "Test for HTTP Basic authentication"
        },
        {
            "type": "JWT Token",
            "headers": ["Authorization"],
            "format": "Bearer <jwt>",
            "description": "Test for JWT token authentication"
        },
        {
            "type": "OAuth 2.0",
            "headers": ["Authorization"],
            "flows": ["client_credentials", "password", "authorization_code"],
            "description": "Test for OAuth 2.0 authentication"
        }
    ]
    
    print("Authentication methods to test:")
    for method in auth_methods:
        print(f"  - {method['type']}: {method['description']}")
    print()
    
    # Common authentication bypass techniques
    bypass_techniques = [
        "Remove authentication headers",
        "Use admin:admin credentials",
        "Test for default passwords",
        "SQL injection in auth parameters",
        "JWT token manipulation",
        "Timing attacks",
        "Session fixation",
        "CORS misconfiguration"
    ]
    
    print("Common authentication bypass techniques:")
    for i, technique in enumerate(bypass_techniques, 1):
        print(f"  {i}. {technique}")
    print()


def example_api_rate_limiting():
    """Example 5: API rate limiting and DoS testing"""
    print("Example 5: API Rate Limiting and DoS Testing")
    print("-" * 48)
    
    config_manager = ConfigManager()
    
    # Rate limiting test scenarios
    rate_limit_tests = [
        {
            "name": "Basic Rate Limiting",
            "requests": 100,
            "timeframe": "1 minute",
            "description": "Test standard rate limiting thresholds"
        },
        {
            "name": "Burst Testing",
            "requests": 10,
            "timeframe": "1 second",
            "description": "Test for burst allowance and recovery"
        },
        {
            "name": "Slowloris Attack",
            "requests": 50,
            "timeframe": "30 seconds",
            "description": "Test connection exhaustion"
        },
        {
            "name": "Parameter Flooding",
            "payloads": 1000,
            "description": "Test request size limits"
        },
        {
            "name": "Concurrent Connections",
            "connections": 50,
            "description": "Test concurrent connection limits"
        }
    ]
    
    print("Rate limiting test scenarios:")
    for i, test in enumerate(rate_limit_tests, 1):
        print(f"{i}. {test['name']}")
        print(f"   Description: {test['description']}")
        if 'requests' in test:
            print(f"   Requests: {test['requests']}")
        if 'timeframe' in test:
            print(f"   Timeframe: {test['timeframe']}")
        print()
    
    # DoS protection bypass techniques
    bypass_methods = [
        "Rotate IP addresses",
        "Use proxy chains",
        "Slow down requests gradually",
        "Test different endpoints",
        "Use different user agents",
        "Vary request parameters",
        "Test during off-peak hours"
    ]
    
    print("DoS protection bypass methods:")
    for method in bypass_methods:
        print(f"  - {method}")
    print()


def main():
    """Main function to run all API discovery examples"""
    print("Enhanced iHunt v2.0 - API Discovery Examples")
    print("=" * 55)
    print()
    
    examples = [
        example_graphql_discovery,
        example_openapi_discovery,
        example_rest_api_testing,
        example_api_authentication,
        example_api_rate_limiting
    ]
    
    for i, example_func in enumerate(examples, 1):
        try:
            example_func()
            if i < len(examples):
                print("-" * 60)
                print()
        except KeyboardInterrupt:
            print("\nExample interrupted by user.")
            break
        except Exception as e:
            print(f"Error in example {i}: {e}")
            continue
    
    print("All API discovery examples completed!")
    print()
    print("Next steps:")
    print("1. Configure scope.json for authorized targets")
    print("2. Set appropriate rate limits")
    print("3. Run compliance mode for comprehensive API testing")
    print("4. Review and test discovered endpoints manually")
    print("5. Document findings in security report")


if __name__ == '__main__':
    main()