#!/usr/bin/env python3
"""
Script para extrair informações de APIs e endpoints do Axway API Manager (APIM)
Autor: Analista de Integração
Descrição: Extrai todas as APIs e seus endpoints que podem ser consumidos por uma aplicação específica
"""

import requests
import json
import subprocess
import argparse
import sys
import os
from urllib3.packages.urllib3.exceptions import InsecureRequestWarning
from datetime import datetime
import csv

# Desabilitar warnings de SSL para ambientes de desenvolvimento
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

class APIMExtractor:
    def __init__(self, apim_host, username, password, org_name=None):
        """
        Inicializa o extrator do APIM

        Args:
            apim_host (str): URL do API Manager (ex: https://apim.empresa.com:8075)
            username (str): Usuário do APIM
            password (str): Senha do usuário
            org_name (str): Nome da organização (opcional)
        """
        self.apim_host = apim_host.rstrip('/')
        self.username = username
        self.password = password
        self.org_name = org_name
        self.session = requests.Session()
        self.session.verify = False  # Para ambientes de desenvolvimento
        self.token = None
        self.org_id = None

    def authenticate(self):
        """Autentica no APIM e obtém token de acesso"""
        try:
            # Endpoint de login do APIM
            login_url = f"{self.apim_host}/api/portal/v1.3/login"

            login_data = {
                "username": self.username,
                "password": self.password
            }

            response = self.session.post(login_url, json=login_data)
            response.raise_for_status()

            # Obter token do cabeçalho ou cookie
            if 'APIMANAGER' in response.cookies:
                self.session.cookies.update(response.cookies)
                print("✓ Autenticação realizada com sucesso")
                return True
            else:
                print("✗ Falha na autenticação - token não encontrado")
                return False

        except requests.exceptions.RequestException as e:
            print(f"✗ Erro na autenticação: {e}")
            return False

    def get_organizations(self):
        """Obtém lista de organizações"""
        try:
            url = f"{self.apim_host}/api/portal/v1.3/organizations"
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"✗ Erro ao obter organizações: {e}")
            return []

    def get_organization_id(self):
        """Obtém ID da organização"""
        if not self.org_name:
            orgs = self.get_organizations()
            if orgs and len(orgs) > 0:
                self.org_id = orgs[0]['id']
                self.org_name = orgs[0]['name']
                print(f"ℹ Usando organização: {self.org_name}")
            return

        orgs = self.get_organizations()
        for org in orgs:
            if org['name'].lower() == self.org_name.lower():
                self.org_id = org['id']
                print(f"ℹ Organização encontrada: {self.org_name} (ID: {self.org_id})")
                return

        print(f"✗ Organização '{self.org_name}' não encontrada")

    def get_applications(self):
        """Obtém lista de aplicações"""
        try:
            url = f"{self.apim_host}/api/portal/v1.3/applications"
            if self.org_id:
                url += f"?field=orgId&op=eq&value={self.org_id}"

            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"✗ Erro ao obter aplicações: {e}")
            return []

    def get_apis(self):
        """Obtém lista de APIs disponíveis"""
        try:
            url = f"{self.apim_host}/api/portal/v1.3/apirepo"
            if self.org_id:
                url += f"?field=organizationId&op=eq&value={self.org_id}"

            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"✗ Erro ao obter APIs: {e}")
            return []

    def get_api_methods(self, api_id):
        """Obtém métodos/endpoints de uma API específica"""
        try:
            url = f"{self.apim_host}/api/portal/v1.3/apirepo/{api_id}/methods"
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"✗ Erro ao obter métodos da API {api_id}: {e}")
            return []

    def get_application_apis(self, app_id):
        """Obtém APIs associadas a uma aplicação específica"""
        try:
            url = f"{self.apim_host}/api/portal/v1.3/applications/{app_id}/apis"
            response = self.session.get(url)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"✗ Erro ao obter APIs da aplicação {app_id}: {e}")
            return []

    def extract_api_info(self, application_name=None):
        """
        Extrai informações completas de APIs e endpoints

        Args:
            application_name (str): Nome da aplicação específica (opcional)
        """
        print(f"🔍 Iniciando extração de APIs do APIM: {self.apim_host}")

        # Autenticar
        if not self.authenticate():
            return None

        # Obter organização
        self.get_organization_id()

        # Obter aplicações
        applications = self.get_applications()
        if not applications:
            print("⚠ Nenhuma aplicação encontrada")
            return None

        # Filtrar por aplicação específica se fornecida
        if application_name:
            applications = [app for app in applications if app['name'].lower() == application_name.lower()]
            if not applications:
                print(f"✗ Aplicação '{application_name}' não encontrada")
                return None

        result = {
            "timestamp": datetime.now().isoformat(),
            "apim_host": self.apim_host,
            "organization": self.org_name,
            "applications": []
        }

        for app in applications:
            print(f"\n📱 Processando aplicação: {app['name']}")

            app_info = {
                "name": app['name'],
                "id": app['id'],
                "description": app.get('description', ''),
                "state": app.get('state', ''),
                "apis": []
            }

            # Obter APIs da aplicação
            app_apis = self.get_application_apis(app['id'])

            for api in app_apis:
                print(f"  📋 Processando API: {api['name']}")

                # Obter endpoints/métodos da API
                methods = self.get_api_methods(api['id'])

                api_info = {
                    "name": api['name'],
                    "id": api['id'],
                    "version": api.get('version', ''),
                    "description": api.get('description', ''),
                    "state": api.get('state', ''),
                    "basePath": api.get('basePath', ''),
                    "endpoints": []
                }

                for method in methods:
                    endpoint_info = {
                        "name": method.get('name', ''),
                        "method": method.get('httpMethod', ''),
                        "path": method.get('uriTemplate', ''),
                        "full_path": f"{api.get('basePath', '')}{method.get('uriTemplate', '')}",
                        "description": method.get('description', ''),
                        "parameters": method.get('parameters', []),
                        "responses": method.get('responses', [])
                    }
                    api_info["endpoints"].append(endpoint_info)

                app_info["apis"].append(api_info)
                print(f"    ✓ {len(api_info['endpoints'])} endpoints encontrados")

            result["applications"].append(app_info)
            print(f"  ✓ {len(app_info['apis'])} APIs processadas")

        return result

    def save_to_json(self, data, filename):
        """Salva dados em arquivo JSON"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"✓ Dados salvos em: {filename}")
        except Exception as e:
            print(f"✗ Erro ao salvar arquivo JSON: {e}")

    def save_to_csv(self, data, filename):
        """Salva dados em arquivo CSV"""
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Cabeçalho
                writer.writerow([
                    'Aplicação', 'API', 'Versão', 'Método HTTP',
                    'Endpoint', 'Caminho Completo', 'Descrição'
                ])

                # Dados
                for app in data.get('applications', []):
                    for api in app.get('apis', []):
                        for endpoint in api.get('endpoints', []):
                            writer.writerow([
                                app['name'],
                                api['name'],
                                api['version'],
                                endpoint['method'],
                                endpoint['path'],
                                endpoint['full_path'],
                                endpoint['description']
                            ])

            print(f"✓ Dados salvos em: {filename}")
        except Exception as e:
            print(f"✗ Erro ao salvar arquivo CSV: {e}")

    def print_summary(self, data):
        """Imprime resumo dos dados extraídos"""
        if not data:
            return

        print(f"\n📊 RESUMO DA EXTRAÇÃO")
        print(f"{'='*50}")
        print(f"Host APIM: {data['apim_host']}")
        print(f"Organização: {data['organization']}")
        print(f"Timestamp: {data['timestamp']}")
        print(f"Total de aplicações: {len(data['applications'])}")

        total_apis = sum(len(app['apis']) for app in data['applications'])
        total_endpoints = sum(
            len(endpoint) for app in data['applications']
            for api in app['apis'] for endpoint in api['endpoints']
        )

        print(f"Total de APIs: {total_apis}")
        print(f"Total de endpoints: {total_endpoints}")

        print(f"\n📱 DETALHES POR APLICAÇÃO:")
        for app in data['applications']:
            print(f"\n  {app['name']} (Estado: {app['state']})")
            for api in app['apis']:
                print(f"    📋 {api['name']} v{api['version']} - {len(api['endpoints'])} endpoints")
                for endpoint in api['endpoints']:
                    print(f"      {endpoint['method']:8} {endpoint['full_path']}")


def main():
    parser = argparse.ArgumentParser(
        description='Extrai APIs e endpoints do Axway APIM',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p admin123
  python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p admin123 -app "MinhaApp"
  python api_extractor.py -host https://apim.empresa.com:8075 -u admin -p admin123 -org "Desenvolvimento"
        """
    )

    parser.add_argument('-host', '--apim-host', required=True,
                       help='URL do API Manager (ex: https://apim.empresa.com:8075)')
    parser.add_argument('-u', '--username', required=True,
                       help='Nome de usuário do APIM')
    parser.add_argument('-p', '--password', required=True,
                       help='Senha do usuário')
    parser.add_argument('-org', '--organization',
                       help='Nome da organização (opcional)')
    parser.add_argument('-app', '--application',
                       help='Nome da aplicação específica (opcional)')
    parser.add_argument('-o', '--output', default='apim_apis',
                       help='Nome base dos arquivos de saída (padrão: apim_apis)')
    parser.add_argument('--format', choices=['json', 'csv', 'both'], default='both',
                       help='Formato de saída (padrão: both)')
    parser.add_argument('--no-summary', action='store_true',
                       help='Não exibir resumo no console')

    args = parser.parse_args()

    # Criar instância do extrator
    extractor = APIMExtractor(
        apim_host=args.apim_host,
        username=args.username,
        password=args.password,
        org_name=args.organization
    )

    # Extrair dados
    data = extractor.extract_api_info(application_name=args.application)

    if not data:
        print("✗ Falha na extração de dados")
        sys.exit(1)

    # Salvar dados
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    if args.format in ['json', 'both']:
        json_filename = f"{args.output}_{timestamp}.json"
        extractor.save_to_json(data, json_filename)

    if args.format in ['csv', 'both']:
        csv_filename = f"{args.output}_{timestamp}.csv"
        extractor.save_to_csv(data, csv_filename)

    # Exibir resumo
    if not args.no_summary:
        extractor.print_summary(data)

    print(f"\n✅ Extração concluída com sucesso!")


if __name__ == "__main__":
    main()
