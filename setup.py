#!/usr/bin/env python3
"""
Setup script para o Extrator de APIs do Axway APIM
Autor: Analista de Integração
"""

from setuptools import setup, find_packages
import os

# Ler arquivo README
def read_readme():
    with open("README.md", "r", encoding="utf-8") as f:
        return f.read()

# Ler requirements
def read_requirements():
    with open("requirements-minimal.txt", "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.startswith("#")]

# Ler versão do arquivo __version__.py se existir, senão usar padrão
def get_version():
    version_file = os.path.join(os.path.dirname(__file__), "version.py")
    if os.path.exists(version_file):
        with open(version_file, "r") as f:
            for line in f:
                if line.startswith("__version__"):
                    return line.split("=")[1].strip().strip('"').strip("'")
    return "1.0.0"

setup(
    name="axway-apim-extractor",
    version=get_version(),
    author="Analista de Integração",
    author_email="integracao@empresa.com",
    description="Extrator de APIs e endpoints do Axway API Manager (APIM)",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/empresa/axway-apim-extractor",
    project_urls={
        "Bug Reports": "https://github.com/empresa/axway-apim-extractor/issues",
        "Source": "https://github.com/empresa/axway-apim-extractor",
        "Documentation": "https://github.com/empresa/axway-apim-extractor/blob/main/README.md",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Systems Administration",
        "Topic :: Internet :: WWW/HTTP :: HTTP Servers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
        "Environment :: Console",
        "Natural Language :: Portuguese (Brazilian)",
    ],
    python_requires=">=3.7",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.2.0",
            "pytest-cov>=2.12.0",
            "black>=21.0.0",
            "flake8>=3.9.0",
            "mypy>=0.910",
        ],
        "analysis": [
            "pandas>=1.3.0",
            "openpyxl>=3.0.0",
            "xlsxwriter>=3.0.0",
        ],
        "security": [
            "cryptography>=3.4.8",
            "bandit>=1.7.0",
            "safety>=2.0.0",
        ],
        "ui": [
            "colorama>=0.4.4",
            "rich>=10.0.0",
            "click>=8.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "apim-extract=api_extractor:main",
            "apim-extract-cli=apimctl_extractor:main",
            "apim-test=test_connection:main",
        ],
    },
    scripts=[
        "extract_apis.sh",
        "install_dependencies.sh",
    ],
    include_package_data=True,
    package_data={
        "": [
            "*.md",
            "*.txt",
            "*.json",
            "*.example",
            "apimctl_*",
        ],
    },
    data_files=[
        ("apim/docs", ["README.md", "examples.md"]),
        ("apim/config", ["config.json.example"]),
        ("apim/bin", ["apimctl_darwin_amd64", "apimctl_linux_amd64"]),
    ],
    zip_safe=False,
    keywords=[
        "axway",
        "apim",
        "api-manager",
        "api-gateway",
        "rest-api",
        "openapi",
        "swagger",
        "integration",
        "extractor",
        "endpoints",
    ],
    platforms=["any"],
)
