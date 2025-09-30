# Extrator de APIs do Axway API Manager (APIM)

Este conjunto de scripts permite extrair informações completas sobre APIs e endpoints do Axway API Manager, incluindo todas as APIs disponíveis para uma aplicação específica e seus respectivos endpoints.

## 📋 Funcionalidades

- ✅ Extração completa de APIs e endpoints por aplicação
- ✅ Suporte a múltiplas organizações
- ✅ Exportação em JSON e CSV
- ✅ Duas abordagens: API REST e CLI (apimctl)
- ✅ Filtragem por aplicação específica
- ✅ Resumo detalhado no console
- ✅ Informações completas de endpoints (métodos, parâmetros, respostas)

## 🚀 Instalação

### Pré-requisitos

- Python 3.7 ou superior
- pip (gerenciador de pacotes Python)

### Instalação Automática (Recomendada)

```bash
# Instalar dependências automaticamente
./install_dependencies.sh

# Ou instalação mínima
./install_dependencies.sh --minimal

# Ou com ambiente virtual
./install_dependencies.sh --venv
```

### Instalação Manual

```bash
# Instalar dependências mínimas
pip install -r requirements-minimal.txt

# Ou instalar dependências completas
pip install -r requirements.txt

# Ou para desenvolvimento
pip install -r requirements-dev.txt
```

### Verificar Instalação

```bash
# Verificar dependências
./install_dependencies.sh --check

# Ou testar conectividade
python test_connection.py --help
```

### Download dos executáveis apimctl

Os executáveis `apimctl_darwin_amd64` e `apimctl_linux_amd64` já estão incluídos no diretório. Para Windows, você pode baixar o executável apropriado do site da Axway.

## 📖 Uso

### Método 1: API REST (api_extractor.py)

Este método usa diretamente as APIs REST do APIM:

```bash
# Extração básica
python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123

# Extração para aplicação específica
python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123 -app "MinhaAplicacao"

# Extração com organização específica
python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123 -org "Desenvolvimento"

# Apenas JSON
python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123 --format json

# Saída personalizada
python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123 -o meu_relatorio

# Sem resumo no console
python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123 --no-summary
```

### Método 2: CLI apimctl (apimctl_extractor.py)

Este método usa a ferramenta de linha de comando apimctl:

```bash
# Extração básica
python apimctl_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123

# Com caminho específico do apimctl
python apimctl_extractor.py --apimctl-path ./apimctl_darwin_amd64 -host https://apim.empresa.com:8075 -u admin -p senha123

# Para aplicação específica
python apimctl_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123 -app "MinhaAplicacao"
```

## 🔧 Parâmetros

### Parâmetros Obrigatórios

| Parâmetro | Descrição | Exemplo |
|-----------|-----------|---------|
| `-host` | URL do API Manager | `https://apim.empresa.com:8075` |
| `-u` | Nome de usuário | `admin` |
| `-p` | Senha do usuário | `senha123` |

### Parâmetros Opcionais

| Parâmetro | Descrição | Padrão | Exemplo |
|-----------|-----------|--------|---------|
| `-org` | Nome da organização | Primeira encontrada | `Desenvolvimento` |
| `-app` | Aplicação específica | Todas | `MinhaApp` |
| `-o` | Nome base dos arquivos | `apim_apis` | `relatorio_apis` |
| `--format` | Formato de saída | `both` | `json`, `csv`, `both` |
| `--no-summary` | Não exibir resumo | - | - |
| `--apimctl-path` | Caminho do apimctl | Auto-detecta | `./apimctl_darwin_amd64` |

## 📁 Arquivos de Saída

### Formato JSON

```json
{
  "timestamp": "2024-01-15T14:30:00",
  "apim_host": "https://apim.empresa.com:8075",
  "organization": "Desenvolvimento",
  "applications": [
    {
      "name": "MinhaApp",
      "id": "app-123",
      "description": "Aplicação de exemplo",
      "state": "approved",
      "apis": [
        {
          "name": "UserAPI",
          "version": "1.0.0",
          "basePath": "/api/v1",
          "endpoints": [
            {
              "method": "GET",
              "path": "/users",
              "full_path": "/api/v1/users",
              "description": "Lista todos os usuários",
              "parameters": [...],
              "responses": [...]
            }
          ]
        }
      ]
    }
  ]
}
```

### Formato CSV

| Aplicação | API | Versão | Método HTTP | Endpoint | Caminho Completo | Descrição |
|-----------|-----|--------|-------------|----------|------------------|-----------|
| MinhaApp | UserAPI | 1.0.0 | GET | /users | /api/v1/users | Lista usuários |
| MinhaApp | UserAPI | 1.0.0 | POST | /users | /api/v1/users | Cria usuário |

## 🔍 Configuração Avançada

### Arquivo de Configuração

Copie `config.json.example` para `config.json` e customize:

```json
{
  "apim": {
    "host": "https://apim.empresa.com:8075",
    "username": "seu_usuario",
    "password": "sua_senha",
    "organization": "Nome_da_Organizacao"
  },
  "extraction": {
    "applications": ["App1", "App2"],
    "output_format": "both",
    "include_deprecated": false
  }
}
```

### Usando com Variáveis de Ambiente

```bash
export APIM_HOST="https://apim.empresa.com:8075"
export APIM_USER="admin"
export APIM_PASS="senha123"

python api_extractor.py -host $APIM_HOST -u $APIM_USER -p $APIM_PASS
```

## 🛠️ Troubleshooting

### Problemas Comuns

#### 1. Erro de SSL/TLS
```bash
# O script já desabilita verificação SSL para desenvolvimento
# Para produção, configure certificados apropriados
```

#### 2. Autenticação falhando
```bash
# Verifique credenciais e URL
# Teste login manual no API Manager
```

#### 3. apimctl não encontrado
```bash
# Especifique caminho completo
python apimctl_extractor.py --apimctl-path /caminho/para/apimctl
```

#### 4. Timeout de rede
```bash
# Para muitas APIs, aumente timeout no código se necessário
# Ou execute por lotes de aplicações
```

### Debug

Para debug detalhado, modifique o código temporariamente:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📊 Exemplos de Saída

### Console (Resumo)
```
🔍 Iniciando extração de APIs do APIM: https://apim.empresa.com:8075
✓ Autenticação realizada com sucesso
ℹ Usando organização: Desenvolvimento

📱 Processando aplicação: MinhaApp
  📋 Processando API: UserAPI
    ✓ 5 endpoints encontrados
  📋 Processando API: OrderAPI
    ✓ 8 endpoints encontrados
  ✓ 2 APIs processadas

📊 RESUMO DA EXTRAÇÃO
==================================================
Host APIM: https://apim.empresa.com:8075
Organização: Desenvolvimento
Total de aplicações: 1
Total de APIs: 2
Total de endpoints: 13

✓ Dados salvos em: apim_apis_20240115_143000.json
✓ Dados salvos em: apim_apis_20240115_143000.csv
✅ Extração concluída com sucesso!
```

## 🔐 Segurança

- ⚠️ **Nunca** comite credenciais no código
- 🔒 Use variáveis de ambiente para dados sensíveis
- 🛡️ Configure SSL adequadamente em produção
- 🔑 Use contas com permissões mínimas necessárias

## 🤝 Contribuição

Para melhorias ou correções:

1. Fork o repositório
2. Crie uma branch para sua feature
3. Faça commit das mudanças
4. Abra um Pull Request

## 📦 Arquivos de Dependências

| Arquivo | Descrição | Uso |
|---------|-----------|-----|
| `requirements-minimal.txt` | Dependências essenciais apenas | Produção mínima |
| `requirements.txt` | Dependências padrão | Uso geral |
| `requirements-dev.txt` | Ferramentas de desenvolvimento | Desenvolvimento |
| `install_dependencies.sh` | Script de instalação automática | Instalação fácil |

### Dependências Essenciais

- **requests**: Para comunicação HTTP com APIM
- **urllib3**: Para manipulação de URLs e SSL

### Dependências Opcionais

- **pandas**: Para análise avançada de dados
- **cryptography**: Para segurança de configurações
- **colorama**: Para saída colorida no terminal
- **rich**: Para interface melhorada

## 📝 Changelog

### v1.0.0
- ✅ Extração via API REST
- ✅ Extração via apimctl CLI
- ✅ Suporte JSON e CSV
- ✅ Filtragem por aplicação
- ✅ Sistema de dependências completo
- ✅ Scripts de instalação automática
- ✅ Documentação completa

## 📧 Suporte

Para dúvidas ou problemas:
- 📋 Abra uma issue no repositório
- 📧 Entre em contato com o time de integração

## ⚖️ Licença

Este script é fornecido "como está" para uso interno da empresa.
