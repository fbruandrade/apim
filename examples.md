# Exemplos Práticos de Uso

Este documento contém exemplos práticos de como usar os scripts de extração de APIs do Axway APIM.

## 🚀 Cenários Comuns

### 1. Primeiro Uso - Teste de Conectividade

Antes de fazer qualquer extração, sempre teste a conectividade:

```bash
# Teste básico
python test_connection.py -host https://apim.empresa.com:8075 -u admin -p senha123

# Teste com timeout personalizado (30 segundos)
python test_connection.py -host https://apim.empresa.com:8075 -u admin -p senha123 -t 30

# Saída em JSON para automação
python test_connection.py -host https://apim.empresa.com:8075 -u admin -p senha123 --json
```

### 2. Extração Completa - Todas as Aplicações

```bash
# Via script wrapper (recomendado)
./extract_apis.sh -h https://apim.empresa.com:8075 -u admin -p senha123

# Via API REST diretamente
python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123

# Via CLI apimctl
python apimctl_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123
```

### 3. Extração por Aplicação Específica

```bash
# Uma aplicação específica
./extract_apis.sh -h https://apim.empresa.com:8075 -u admin -p senha123 -a "ECommerce API"

# Com organização específica
python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123 -org "Desenvolvimento" -app "Mobile App"
```

### 4. Formatos de Saída Específicos

```bash
# Apenas JSON
./extract_apis.sh -h https://apim.empresa.com:8075 -u admin -p senha123 --format json

# Apenas CSV
python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p senha123 --format csv

# Ambos (padrão)
./extract_apis.sh -h https://apim.empresa.com:8075 -u admin -p senha123 --format both
```

## 📊 Cenários de Análise

### 1. Inventário Completo de APIs

Para fazer um levantamento completo de todas as APIs e endpoints:

```bash
# Extração completa com ambos os métodos
./extract_apis.sh \
  -h https://apim.empresa.com:8075 \
  -u admin \
  -p senha123 \
  --method both \
  --format both \
  --output ./relatorios/inventario_$(date +%Y%m%d)
```

### 2. Análise de Aplicação Específica

Para analisar apenas uma aplicação crítica:

```bash
# Foco em uma aplicação
python api_extractor.py \
  -host https://apim.empresa.com:8075 \
  -u admin \
  -p senha123 \
  -app "Core Banking API" \
  -o relatorio_core_banking \
  --format csv
```

### 3. Auditoria de Segurança

Para auditoria de segurança, extrair informações detalhadas:

```bash
# Extração detalhada com informações de segurança
python apimctl_extractor.py \
  -host https://apim.empresa.com:8075 \
  -u auditor \
  -p senha_auditoria \
  --format json \
  -o auditoria_seguranca_$(date +%Y%m%d)
```

## 🔧 Automação e Scripts

### 1. Script de Backup Diário

Crie um script `backup_apis.sh`:

```bash
#!/bin/bash

# Configurações
APIM_HOST="https://apim.empresa.com:8075"
APIM_USER="backup_user"
APIM_PASS="backup_password"
BACKUP_DIR="/backups/apim"
DATE=$(date +%Y%m%d_%H%M%S)

# Criar diretório de backup
mkdir -p "$BACKUP_DIR/$DATE"

# Executar extração
cd /caminho/para/scripts/apim
./extract_apis.sh \
  -h "$APIM_HOST" \
  -u "$APIM_USER" \
  -p "$APIM_PASS" \
  --output "$BACKUP_DIR/$DATE" \
  --format both \
  --method both

# Log de sucesso
if [ $? -eq 0 ]; then
    echo "$(date): Backup realizado com sucesso em $BACKUP_DIR/$DATE" >> /var/log/apim_backup.log
else
    echo "$(date): ERRO no backup" >> /var/log/apim_backup.log
fi
```

### 2. Monitoramento de Mudanças

Para detectar mudanças nas APIs:

```bash
#!/bin/bash

# Diretórios
CURRENT_DIR="/tmp/apim_current"
PREVIOUS_DIR="/tmp/apim_previous"
REPORTS_DIR="/reports/apim_changes"

# Mover backup atual para anterior
mv "$CURRENT_DIR" "$PREVIOUS_DIR" 2>/dev/null

# Nova extração
./extract_apis.sh \
  -h https://apim.empresa.com:8075 \
  -u monitor \
  -p senha123 \
  --output "$CURRENT_DIR" \
  --format json

# Comparar se existe backup anterior
if [ -d "$PREVIOUS_DIR" ]; then
    # Usar diff ou ferramenta de comparação JSON
    diff -r "$PREVIOUS_DIR" "$CURRENT_DIR" > "$REPORTS_DIR/changes_$(date +%Y%m%d).diff"
fi
```

### 3. Relatório por Organização

```bash
#!/bin/bash

# Lista de organizações
ORGANIZATIONS=("Desenvolvimento" "Produção" "Homologação")
BASE_OUTPUT="/reports/por_organizacao"

for org in "${ORGANIZATIONS[@]}"; do
    echo "Processando organização: $org"

    ORG_DIR="$BASE_OUTPUT/$(echo $org | tr ' ' '_' | tr '[:upper:]' '[:lower:]')"
    mkdir -p "$ORG_DIR"

    python api_extractor.py \
      -host https://apim.empresa.com:8075 \
      -u admin \
      -p senha123 \
      -org "$org" \
      -o "$ORG_DIR/apis_$(date +%Y%m%d)" \
      --format both
done
```

## 🐍 Uso Programático em Python

### 1. Integração Simples

```python
#!/usr/bin/env python3
import subprocess
import json
import sys

def extract_apis(host, username, password, application=None):
    """Extrai APIs usando o script Python"""

    cmd = [
        'python3', 'api_extractor.py',
        '-host', host,
        '-u', username,
        '-p', password,
        '--format', 'json'
    ]

    if application:
        cmd.extend(['-app', application])

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"Erro na extração: {result.stderr}")
        return None

    # Encontrar arquivo JSON gerado
    # (implementar lógica para encontrar o arquivo mais recente)
    return "caminho_para_arquivo.json"

# Uso
json_file = extract_apis(
    host="https://apim.empresa.com:8075",
    username="admin",
    password="senha123",
    application="MinhaApp"
)

if json_file:
    with open(json_file, 'r') as f:
        data = json.load(f)
        print(f"Extraídas {len(data['applications'])} aplicações")
```

### 2. Análise dos Dados Extraídos

```python
#!/usr/bin/env python3
import json
import csv
from collections import Counter

def analyze_apis(json_file):
    """Analisa dados extraídos das APIs"""

    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Estatísticas gerais
    total_apps = len(data['applications'])
    total_apis = sum(len(app['apis']) for app in data['applications'])
    total_endpoints = sum(
        len(api['endpoints'])
        for app in data['applications']
        for api in app['apis']
    )

    print(f"📊 ESTATÍSTICAS")
    print(f"Aplicações: {total_apps}")
    print(f"APIs: {total_apis}")
    print(f"Endpoints: {total_endpoints}")

    # Métodos HTTP mais comuns
    methods = []
    for app in data['applications']:
        for api in app['apis']:
            for endpoint in api['endpoints']:
                methods.append(endpoint['method'])

    method_counts = Counter(methods)
    print(f"\n🔗 MÉTODOS HTTP:")
    for method, count in method_counts.most_common():
        print(f"  {method}: {count}")

    # APIs com mais endpoints
    api_endpoint_counts = []
    for app in data['applications']:
        for api in app['apis']:
            api_endpoint_counts.append({
                'app': app['name'],
                'api': api['name'],
                'endpoints': len(api['endpoints'])
            })

    print(f"\n📈 TOP 5 APIs (por número de endpoints):")
    sorted_apis = sorted(api_endpoint_counts, key=lambda x: x['endpoints'], reverse=True)
    for api_info in sorted_apis[:5]:
        print(f"  {api_info['api']} ({api_info['app']}): {api_info['endpoints']} endpoints")

# Uso
analyze_apis('apim_apis_20240130_143000.json')
```

## 🔍 Troubleshooting com Exemplos

### 1. Problemas de Conectividade

```bash
# Teste detalhado de rede
curl -k -v https://apim.empresa.com:8075/api/portal/v1.3

# Teste com timeout específico
python test_connection.py -host https://apim.empresa.com:8075 -u admin -p senha123 -t 60

# Debug de SSL
openssl s_client -connect apim.empresa.com:8075 -servername apim.empresa.com
```

### 2. Problemas de Autenticação

```bash
# Testar credenciais manualmente
curl -k -X POST https://apim.empresa.com:8075/api/portal/v1.3/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"senha123"}'

# Verificar organizações disponíveis
python -c "
from api_extractor import APIMExtractor
extractor = APIMExtractor('https://apim.empresa.com:8075', 'admin', 'senha123')
if extractor.authenticate():
    orgs = extractor.get_organizations()
    print('Organizações:', [org['name'] for org in orgs])
"
```

### 3. Problemas com Grandes Volumes

```bash
# Processar por aplicação individual
APPS=("App1" "App2" "App3")
for app in "${APPS[@]}"; do
    echo "Processando: $app"
    python api_extractor.py \
      -host https://apim.empresa.com:8075 \
      -u admin \
      -p senha123 \
      -app "$app" \
      -o "relatorio_$app" \
      --format json
    sleep 5  # Pausa entre extrações
done
```

## 📅 Agendamento (Cron)

### 1. Backup Diário às 2h da manhã

```bash
# Editar crontab
crontab -e

# Adicionar linha:
0 2 * * * /caminho/para/apim/extract_apis.sh -h https://apim.empresa.com:8075 -u backup_user -p backup_pass --output /backups/apim/$(date +\%Y\%m\%d) --format both >> /var/log/apim_backup.log 2>&1
```

### 2. Relatório Semanal (Segundas-feiras às 8h)

```bash
0 8 * * 1 /caminho/para/apim/generate_weekly_report.sh >> /var/log/apim_weekly.log 2>&1
```

## 🔄 Integração com Ferramentas

### 1. Envio por Email

```bash
#!/bin/bash
# Após extração, enviar por email

REPORT_FILE="apim_apis_$(date +%Y%m%d).csv"

# Extrair dados
./extract_apis.sh -h https://apim.empresa.com:8075 -u admin -p senha123 --format csv

# Enviar por email
echo "Relatório de APIs em anexo" | mail -s "Relatório APIM - $(date +%d/%m/%Y)" -A "$REPORT_FILE" equipe@empresa.com
```

### 2. Upload para SharePoint/OneDrive

```python
# Exemplo com Microsoft Graph API
import requests
import json

def upload_to_sharepoint(file_path, access_token):
    """Upload de arquivo para SharePoint"""

    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    # Implementar upload usando Graph API
    # ...
```

### 3. Integração com Slack

```bash
#!/bin/bash
# Notificar equipe via Slack após extração

WEBHOOK_URL="https://hooks.slack.com/services/YOUR/WEBHOOK/URL"

./extract_apis.sh -h https://apim.empresa.com:8075 -u admin -p senha123

if [ $? -eq 0 ]; then
    MESSAGE="✅ Extração de APIs realizada com sucesso! $(date)"
else
    MESSAGE="❌ Falha na extração de APIs! $(date)"
fi

curl -X POST -H 'Content-type: application/json' \
  --data "{\"text\":\"$MESSAGE\"}" \
  "$WEBHOOK_URL"
```

## 📋 Checklist de Melhores Práticas

### ✅ Antes da Extração
- [ ] Testar conectividade com `test_connection.py`
- [ ] Verificar credenciais e permissões
- [ ] Confirmar organizações disponíveis
- [ ] Definir diretório de saída
- [ ] Verificar espaço em disco

### ✅ Durante a Extração
- [ ] Monitorar logs de erro
- [ ] Verificar se todos os métodos funcionaram
- [ ] Confirmar geração de arquivos

### ✅ Após a Extração
- [ ] Validar integridade dos arquivos JSON/CSV
- [ ] Fazer backup dos dados extraídos
- [ ] Documentar quaisquer problemas encontrados
- [ ] Compartilhar relatórios com stakeholders

## 🚨 Casos de Emergência

### 1. Recuperação Rápida de Informações

```bash
# Extração rápida de aplicação crítica
python api_extractor.py \
  -host https://apim.empresa.com:8075 \
  -u admin \
  -p senha123 \
  -app "Sistema Crítico" \
  --format csv \
  --no-summary
```

### 2. Verificação de API Específica

```bash
# Usar apimctl para verificar API específica
./apimctl_darwin_amd64 api get "NomeAPI" -v "1.0" -o json
```

### 3. Extração Mínima para Debug

```bash
# Apenas listar aplicações e APIs (sem endpoints)
python -c "
from api_extractor import APIMExtractor
extractor = APIMExtractor('https://apim.empresa.com:8075', 'admin', 'senha123')
extractor.authenticate()
apps = extractor.get_applications()
for app in apps[:3]:  # Apenas 3 primeiras
    print(f'App: {app[\"name\"]} - APIs: {len(extractor.get_application_apis(app[\"id\"]))}')
"
```

---

💡 **Dica**: Sempre mantenha logs detalhados das extrações para facilitar troubleshooting e auditoria!
