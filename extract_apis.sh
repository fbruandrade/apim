#!/bin/bash

# Script wrapper para extrair APIs do Axway APIM
# Autor: Analista de Integração
# Descrição: Wrapper simplificado para os scripts Python de extração

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configurações padrão
DEFAULT_OUTPUT_DIR="./extractions"
DEFAULT_FORMAT="both"

# Função para exibir ajuda
show_help() {
    echo -e "${BLUE}🔧 Extrator de APIs do Axway APIM${NC}"
    echo "======================================"
    echo
    echo "Uso: $0 [OPÇÕES]"
    echo
    echo "Opções obrigatórias:"
    echo "  -h, --host URL          URL do API Manager (ex: https://apim.empresa.com:8075)"
    echo "  -u, --user USER         Nome de usuário do APIM"
    echo "  -p, --password PASS     Senha do usuário"
    echo
    echo "Opções adicionais:"
    echo "  -a, --app APP           Aplicação específica (opcional)"
    echo "  -o, --org ORG           Organização específica (opcional)"
    echo "  --output DIR            Diretório de saída (padrão: $DEFAULT_OUTPUT_DIR)"
    echo "  --format FORMAT         Formato: json, csv, both (padrão: $DEFAULT_FORMAT)"
    echo "  --method METHOD         Método: rest, cli, both (padrão: both)"
    echo "  --test                  Apenas testar conectividade"
    echo "  --no-summary            Não exibir resumo"
    echo "  --help                  Exibir esta ajuda"
    echo
    echo "Exemplos:"
    echo "  $0 -h https://apim.empresa.com:8075 -u admin -p senha123"
    echo "  $0 -h https://apim.empresa.com:8075 -u admin -p senha123 -a \"MinhaApp\""
    echo "  $0 -h https://apim.empresa.com:8075 -u admin -p senha123 --test"
    echo "  $0 -h https://apim.empresa.com:8075 -u admin -p senha123 --method rest"
}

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

# Função para verificar dependências
check_dependencies() {
    log_info "Verificando dependências..."

    # Verificar Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 não encontrado. Instale Python 3.6+"
        exit 1
    fi

    # Verificar bibliotecas Python
    if ! python3 -c "import requests" &> /dev/null; then
        log_warning "Biblioteca 'requests' não encontrada. Instalando..."
        pip3 install requests || {
            log_error "Falha ao instalar 'requests'. Execute: pip3 install requests"
            exit 1
        }
    fi

    log_success "Dependências OK"
}

# Função para criar diretório de saída
create_output_dir() {
    local output_dir="$1"
    if [ ! -d "$output_dir" ]; then
        mkdir -p "$output_dir" || {
            log_error "Não foi possível criar diretório: $output_dir"
            exit 1
        }
        log_info "Diretório criado: $output_dir"
    fi
}

# Função para testar conectividade
test_connectivity() {
    log_info "Testando conectividade..."
    python3 test_connection.py \
        --apim-host "$HOST" \
        --username "$USERNAME" \
        --password "$PASSWORD" || {
        log_error "Teste de conectividade falhou!"
        exit 1
    }
    log_success "Conectividade OK"
}

# Função para extrair usando API REST
extract_via_rest() {
    log_info "Extraindo via API REST..."

    local cmd="python3 api_extractor.py -host \"$HOST\" -u \"$USERNAME\" -p \"$PASSWORD\""

    [ -n "$APPLICATION" ] && cmd="$cmd -app \"$APPLICATION\""
    [ -n "$ORGANIZATION" ] && cmd="$cmd -org \"$ORGANIZATION\""
    [ -n "$OUTPUT_DIR" ] && cmd="$cmd -o \"$OUTPUT_DIR/apim_apis_rest\""
    [ -n "$FORMAT" ] && cmd="$cmd --format \"$FORMAT\""
    [ "$NO_SUMMARY" = true ] && cmd="$cmd --no-summary"

    eval $cmd || {
        log_error "Falha na extração via API REST"
        return 1
    }

    log_success "Extração via API REST concluída"
    return 0
}

# Função para extrair usando CLI
extract_via_cli() {
    log_info "Extraindo via apimctl CLI..."

    # Verificar se apimctl existe
    if [ ! -f "apimctl_$(uname -s | tr '[:upper:]' '[:lower:]')_amd64" ] && ! command -v apimctl &> /dev/null; then
        log_warning "apimctl não encontrado, pulando extração via CLI"
        return 1
    fi

    local cmd="python3 apimctl_extractor.py -host \"$HOST\" -u \"$USERNAME\" -p \"$PASSWORD\""

    [ -n "$APPLICATION" ] && cmd="$cmd -app \"$APPLICATION\""
    [ -n "$ORGANIZATION" ] && cmd="$cmd -org \"$ORGANIZATION\""
    [ -n "$OUTPUT_DIR" ] && cmd="$cmd -o \"$OUTPUT_DIR/apim_apis_cli\""
    [ -n "$FORMAT" ] && cmd="$cmd --format \"$FORMAT\""
    [ "$NO_SUMMARY" = true ] && cmd="$cmd --no-summary"

    eval $cmd || {
        log_error "Falha na extração via CLI"
        return 1
    }

    log_success "Extração via CLI concluída"
    return 0
}

# Função principal de extração
extract_apis() {
    local rest_success=false
    local cli_success=false

    case "$METHOD" in
        "rest")
            extract_via_rest && rest_success=true
            ;;
        "cli")
            extract_via_cli && cli_success=true
            ;;
        "both"|*)
            extract_via_rest && rest_success=true
            extract_via_cli && cli_success=true
            ;;
    esac

    if [ "$rest_success" = true ] || [ "$cli_success" = true ]; then
        log_success "Extração concluída!"
        log_info "Arquivos salvos em: $OUTPUT_DIR"

        # Listar arquivos gerados
        if [ -d "$OUTPUT_DIR" ]; then
            echo
            log_info "Arquivos gerados:"
            ls -la "$OUTPUT_DIR"/*.{json,csv} 2>/dev/null | while read file; do
                echo "  📄 $(basename "$file")"
            done
        fi
    else
        log_error "Todas as extrações falharam!"
        exit 1
    fi
}

# Variáveis
HOST=""
USERNAME=""
PASSWORD=""
APPLICATION=""
ORGANIZATION=""
OUTPUT_DIR="$DEFAULT_OUTPUT_DIR"
FORMAT="$DEFAULT_FORMAT"
METHOD="both"
TEST_ONLY=false
NO_SUMMARY=false

# Parse de argumentos
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--host)
            HOST="$2"
            shift 2
            ;;
        -u|--user)
            USERNAME="$2"
            shift 2
            ;;
        -p|--password)
            PASSWORD="$2"
            shift 2
            ;;
        -a|--app)
            APPLICATION="$2"
            shift 2
            ;;
        -o|--org)
            ORGANIZATION="$2"
            shift 2
            ;;
        --output)
            OUTPUT_DIR="$2"
            shift 2
            ;;
        --format)
            FORMAT="$2"
            shift 2
            ;;
        --method)
            METHOD="$2"
            shift 2
            ;;
        --test)
            TEST_ONLY=true
            shift
            ;;
        --no-summary)
            NO_SUMMARY=true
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

# Validar argumentos obrigatórios
if [ -z "$HOST" ] || [ -z "$USERNAME" ] || [ -z "$PASSWORD" ]; then
    log_error "Parâmetros obrigatórios faltando!"
    echo
    show_help
    exit 1
fi

# Remover barra final da URL se presente
HOST="${HOST%/}"

# Validar formato
if [[ ! "$FORMAT" =~ ^(json|csv|both)$ ]]; then
    log_error "Formato inválido: $FORMAT. Use: json, csv ou both"
    exit 1
fi

# Validar método
if [[ ! "$METHOD" =~ ^(rest|cli|both)$ ]]; then
    log_error "Método inválido: $METHOD. Use: rest, cli ou both"
    exit 1
fi

# Banner
echo -e "${BLUE}"
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                    Extrator de APIs - APIM                   ║"
echo "║                     Axway API Manager                        ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Mostrar configuração
log_info "Configuração:"
echo "  🌐 Host: $HOST"
echo "  👤 Usuário: $USERNAME"
[ -n "$APPLICATION" ] && echo "  📱 Aplicação: $APPLICATION"
[ -n "$ORGANIZATION" ] && echo "  🏢 Organização: $ORGANIZATION"
echo "  📁 Saída: $OUTPUT_DIR"
echo "  📄 Formato: $FORMAT"
echo "  🔧 Método: $METHOD"
echo

# Verificar dependências
check_dependencies

# Se for apenas teste, executar e sair
if [ "$TEST_ONLY" = true ]; then
    test_connectivity
    exit 0
fi

# Criar diretório de saída
create_output_dir "$OUTPUT_DIR"

# Testar conectividade
test_connectivity

# Extrair APIs
extract_apis

echo
log_success "Processo concluído com sucesso! 🎉"
