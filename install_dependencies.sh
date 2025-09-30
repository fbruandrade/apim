#!/bin/bash

# Script de instalação das dependências para os scripts de extração de APIs do Axway APIM
# Autor: Analista de Integração
# Descrição: Instala todas as dependências necessárias para execução dos scripts

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Função para logging
log_info() {
    echo -e "${BLUE}ℹ️ $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️ $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Função para exibir ajuda
show_help() {
    echo -e "${BLUE}🔧 Instalador de Dependências - Extrator de APIs APIM${NC}"
    echo "========================================================"
    echo
    echo "Uso: $0 [OPÇÕES]"
    echo
    echo "Opções:"
    echo "  --minimal     Instala apenas dependências mínimas"
    echo "  --dev         Instala dependências de desenvolvimento"
    echo "  --upgrade     Atualiza dependências existentes"
    echo "  --user        Instala apenas para o usuário atual"
    echo "  --venv        Cria e usa ambiente virtual"
    echo "  --check       Apenas verifica dependências sem instalar"
    echo "  --help        Exibe esta ajuda"
    echo
    echo "Exemplos:"
    echo "  $0                # Instalação padrão"
    echo "  $0 --minimal      # Apenas dependências essenciais"
    echo "  $0 --dev          # Com ferramentas de desenvolvimento"
    echo "  $0 --venv         # Em ambiente virtual"
}

# Verificar Python
check_python() {
    log_info "Verificando versão do Python..."

    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 não encontrado!"
        echo "  Instale Python 3.7 ou superior:"
        echo "  - Ubuntu/Debian: sudo apt-get install python3 python3-pip"
        echo "  - CentOS/RHEL: sudo yum install python3 python3-pip"
        echo "  - macOS: brew install python3"
        exit 1
    fi

    PYTHON_VERSION=$(python3 -c "import sys; print('.'.join(map(str, sys.version_info[:2])))")
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

    if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 7 ]); then
        log_error "Python $PYTHON_VERSION encontrado, mas é necessário Python 3.7+"
        exit 1
    fi

    log_success "Python $PYTHON_VERSION encontrado"
}

# Verificar pip
check_pip() {
    log_info "Verificando pip..."

    if ! command -v pip3 &> /dev/null; then
        log_warning "pip3 não encontrado, tentando instalar..."

        if command -v apt-get &> /dev/null; then
            sudo apt-get update && sudo apt-get install -y python3-pip
        elif command -v yum &> /dev/null; then
            sudo yum install -y python3-pip
        elif command -v brew &> /dev/null; then
            brew install pip
        else
            log_error "Não foi possível instalar pip automaticamente"
            echo "  Instale pip manualmente e execute o script novamente"
            exit 1
        fi
    fi

    log_success "pip encontrado"
}

# Criar ambiente virtual
create_venv() {
    VENV_DIR="venv_apim"

    log_info "Criando ambiente virtual em $VENV_DIR..."

    python3 -m venv "$VENV_DIR" || {
        log_error "Falha ao criar ambiente virtual"
        exit 1
    }

    log_info "Ativando ambiente virtual..."
    source "$VENV_DIR/bin/activate" || {
        log_error "Falha ao ativar ambiente virtual"
        exit 1
    }

    log_success "Ambiente virtual criado e ativado"
    log_warning "Para ativar manualmente: source $VENV_DIR/bin/activate"
}

# Instalar dependências
install_dependencies() {
    local requirements_file="$1"
    local pip_args="$2"

    if [ ! -f "$requirements_file" ]; then
        log_error "Arquivo de requirements não encontrado: $requirements_file"
        exit 1
    fi

    log_info "Instalando dependências de $requirements_file..."

    pip3 install $pip_args -r "$requirements_file" || {
        log_error "Falha na instalação das dependências"
        exit 1
    }

    log_success "Dependências instaladas com sucesso"
}

# Verificar instalação
check_installation() {
    log_info "Verificando instalação..."

    # Testar importação das bibliotecas principais
    python3 -c "
import requests
import urllib3
import json
import sys
import subprocess
print('✅ Todas as bibliotecas principais importadas com sucesso')
" || {
        log_error "Falha na verificação das dependências"
        exit 1
    }

    # Testar conectividade básica
    python3 -c "
import requests
try:
    response = requests.get('https://httpbin.org/get', timeout=5)
    print('✅ Conectividade HTTP testada com sucesso')
except:
    print('⚠️ Teste de conectividade falhou (normal se não houver internet)')
"

    log_success "Verificação concluída"
}

# Verificar dependências sem instalar
check_only() {
    log_info "Verificando dependências existentes..."

    echo "Dependências Python:"
    python3 -c "
import sys
print(f'Python: {sys.version}')

try:
    import requests
    print(f'✅ requests: {requests.__version__}')
except ImportError:
    print('❌ requests: não instalado')

try:
    import urllib3
    print(f'✅ urllib3: {urllib3.__version__}')
except ImportError:
    print('❌ urllib3: não instalado')

try:
    import json
    print('✅ json: built-in')
except ImportError:
    print('❌ json: erro crítico')

try:
    import csv
    print('✅ csv: built-in')
except ImportError:
    print('❌ csv: erro crítico')
"

    echo
    log_info "Verificando executáveis apimctl..."

    if [ -f "apimctl_darwin_amd64" ]; then
        echo "✅ apimctl_darwin_amd64: encontrado"
    else
        echo "❌ apimctl_darwin_amd64: não encontrado"
    fi

    if [ -f "apimctl_linux_amd64" ]; then
        echo "✅ apimctl_linux_amd64: encontrado"
    else
        echo "❌ apimctl_linux_amd64: não encontrado"
    fi
}

# Variáveis padrão
MINIMAL=false
DEV=false
UPGRADE=false
USER=false
VENV=false
CHECK_ONLY=false

# Parse de argumentos
while [[ $# -gt 0 ]]; do
    case $1 in
        --minimal)
            MINIMAL=true
            shift
            ;;
        --dev)
            DEV=true
            shift
            ;;
        --upgrade)
            UPGRADE=true
            shift
            ;;
        --user)
            USER=true
            shift
            ;;
        --venv)
            VENV=true
            shift
            ;;
        --check)
            CHECK_ONLY=true
            shift
            ;;
        --help)
            show_help
            exit 0
            ;;
        *)
            echo "Opção desconhecida: $1"
            show_help
            exit 1
            ;;
    esac
done

# Banner
echo -e "${BLUE}"
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║              Instalador de Dependências - APIM               ║"
echo "║                 Extrator de APIs Axway                       ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Se for apenas verificação
if [ "$CHECK_ONLY" = true ]; then
    check_only
    exit 0
fi

# Verificações básicas
check_python
check_pip

# Criar ambiente virtual se solicitado
if [ "$VENV" = true ]; then
    create_venv
fi

# Determinar arquivo de requirements
if [ "$MINIMAL" = true ]; then
    REQUIREMENTS_FILE="requirements-minimal.txt"
    log_info "Modo: Instalação mínima"
elif [ "$DEV" = true ]; then
    REQUIREMENTS_FILE="requirements-dev.txt"
    log_info "Modo: Desenvolvimento completo"
else
    REQUIREMENTS_FILE="requirements.txt"
    log_info "Modo: Instalação padrão"
fi

# Determinar argumentos do pip
PIP_ARGS=""
if [ "$UPGRADE" = true ]; then
    PIP_ARGS="$PIP_ARGS --upgrade"
fi

if [ "$USER" = true ]; then
    PIP_ARGS="$PIP_ARGS --user"
fi

# Instalar dependências
install_dependencies "$REQUIREMENTS_FILE" "$PIP_ARGS"

# Verificar instalação
check_installation

# Instruções finais
echo
log_success "Instalação concluída com sucesso! 🎉"
echo
log_info "Próximos passos:"
echo "  1. Testar conectividade: python3 test_connection.py --help"
echo "  2. Extrair APIs: ./extract_apis.sh --help"
echo "  3. Ver exemplos: cat examples.md"

if [ "$VENV" = true ]; then
    echo
    log_warning "Lembre-se de ativar o ambiente virtual:"
    echo "  source venv_apim/bin/activate"
fi

echo
log_info "Documentação completa em: README.md"
