#!/usr/bin/env python3
"""
Informações de versão para o Extrator de APIs do Axway APIM
Autor: Analista de Integração
"""

__version__ = "1.0.0"
__version_info__ = (1, 0, 0)
__author__ = "Analista de Integração"
__email__ = "integracao@empresa.com"
__license__ = "MIT"
__copyright__ = "Copyright 2024, Empresa"
__description__ = "Extrator de APIs e endpoints do Axway API Manager (APIM)"
__url__ = "https://github.com/empresa/axway-apim-extractor"

# Informações de build
__build_date__ = "2024-01-30"
__python_requires__ = ">=3.7"

# Compatibilidade com versões do APIM
__supported_apim_versions__ = [
    "7.7.0",
    "7.7.1",
    "7.7.2",
    "7.8.0",
    "7.8.1",
    "7.8.2",
    "7.9.0",
    "7.9.1",
]

# Changelog resumido
__changelog__ = {
    "1.0.0": [
        "Extração via API REST do APIM",
        "Extração via CLI apimctl",
        "Suporte para JSON e CSV",
        "Teste de conectividade",
        "Filtragem por aplicação e organização",
        "Scripts de automação",
        "Documentação completa",
    ]
}

def get_version():
    """Retorna a versão atual"""
    return __version__

def get_version_info():
    """Retorna informações detalhadas da versão"""
    return {
        "version": __version__,
        "version_info": __version_info__,
        "author": __author__,
        "description": __description__,
        "supported_apim_versions": __supported_apim_versions__,
        "python_requires": __python_requires__,
    }

if __name__ == "__main__":
    print(f"Axway APIM Extractor v{__version__}")
    print(f"Autor: {__author__}")
    print(f"Descrição: {__description__}")
    print(f"Versões APIM suportadas: {', '.join(__supported_apim_versions__)}")
