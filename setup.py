from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="enhanced-ihunt-v2",
    version="2.0.0",
    author="Enhanced iHunt Project",
    author_email="indepthclues@gmail.com",
    description="Enterprise-grade input discovery and security testing tool",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Black0ffR/enhanced-ihunt-v2",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Information Technology",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Internet",
        "Topic :: Security",
        "Topic :: Software Development :: Testing",
        "Topic :: System :: Systems Administration",
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.0",
        "urllib3>=2.0.0",
        "python-dotenv>=1.0.0",
        "lxml>=4.9.0",
        "colorama>=0.4.6",
        "pyyaml>=6.0",
        "werkzeug>=2.3.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "bandit[toml]>=1.7.0",
            "safety>=2.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
        "docs": [
            "sphinx>=5.0.0",
            "sphinx-rtd-theme>=1.2.0",
            "myst-parser>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "enhanced-ihunt=enhanced_ihunt_v2:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["config/*.json", "config/*.ini"],
    },
)