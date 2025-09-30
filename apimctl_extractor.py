#!/usr/bin/env python3
"""
Script alternativo para extrair informações de APIs usando apimctl CLI
Autor: Analista de Integração
Descrição: Extrai todas as APIs e seus endpoints usando a ferramenta de linha de comando apimctl
"""

import subprocess
import json
import sys
import os
import argparse
import platform
from datetime import datetime
import csv

class APIMCTLExtractor:
    def __init__(self, apimctl_path=None):
        """
        Inicializa o extrator usando apimctl

        Args:
            apimctl_path (str): Caminho para o executável apimctl (opcional)
        """
        self.apimctl_path = self._find_apimctl(apimctl_path)
        if not self.apimctl_path:
            raise FileNotFoundError("apimctl não encontrado. Verifique se está no PATH ou forneça o caminho completo.")

    def _find_apimctl(self, provided_path=None):
        """Encontra o executável apimctl"""
        if provided_path and os.path.isfile(provided_path):
            return provided_path

        # Verificar no diretório atual
        current_dir = os.path.dirname(os.path.abspath(__file__))

        # Determinar o nome do executável baseado no sistema operacional
        system = platform.system().lower()
        if system == "darwin":
            apimctl_name = "apimctl_darwin_amd64"
        elif system == "linux":
            apimctl_name = "apimctl_linux_amd64"
        elif system == "windows":
            apimctl_name = "apimctl_windows_amd64.exe"
        else:
            apimctl_name = "apimctl"

        # Verificar no diretório atual
        local_path = os.path.join(current_dir, apimctl_name)
        if os.path.isfile(local_path):
            os.chmod(local_path, 0o755)  # Tornar executável
            return local_path

        # Verificar no PATH
        try:
            result = subprocess.run(['which', 'apimctl'],
                                  capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
        except:
            pass

        return None

    def _run_command(self, command, capture_output=True):
        """Executa comando apimctl"""
        try:
            full_command = [self.apimctl_path] + command
            print(f"🔧 Executando: {' '.join(full_command)}")

            result = subprocess.run(
                full_command,
                capture_output=capture_output,
                text=True,
                check=False
            )

            if result.returncode != 0:
                print(f"⚠ Comando falhou (código {result.returncode}): {result.stderr}")
                return None

            return result.stdout

        except Exception as e:
            print(f"✗ Erro ao executar comando: {e}")
            return None

    def setup_environment(self, host, username, password, organization=None):
        """Configura ambiente apimctl"""
        print("🔧 Configurando ambiente apimctl...")

        # Configurar servidor
        config_cmd = ['config', 'set', '--host', host, '--username', username]
        if organization:
            config_cmd.extend(['--organization', organization])

        result = self._run_command(config_cmd)
        if result is None:
            return False

        # Login
        login_cmd = ['login', '--password', password]
        result = self._run_command(login_cmd)
        if result is None:
            return False

        print("✓ Ambiente configurado com sucesso")
        return True

    def get_applications(self):
        """Obtém lista de aplicações usando apimctl"""
        print("📱 Obtendo lista de aplicações...")

        result = self._run_command(['app', 'get', '-o', 'json'])
        if not result:
            return []

        try:
            apps = json.loads(result)
            if isinstance(apps, list):
                return apps
            elif isinstance(apps, dict) and 'applications' in apps:
                return apps['applications']
            else:
                return [apps] if apps else []
        except json.JSONDecodeError:
            print("✗ Erro ao decodificar JSON das aplicações")
            return []

    def get_apis(self):
        """Obtém lista de APIs usando apimctl"""
        print("📋 Obtendo lista de APIs...")

        result = self._run_command(['api', 'get', '-o', 'json'])
        if not result:
            return []

        try:
            apis = json.loads(result)
            if isinstance(apis, list):
                return apis
            elif isinstance(apis, dict) and 'apis' in apis:
                return apis['apis']
            else:
                return [apis] if apis else []
        except json.JSONDecodeError:
            print("✗ Erro ao decodificar JSON das APIs")
            return []

    def get_api_details(self, api_name, api_version=None):
        """Obtém detalhes de uma API específica"""
        cmd = ['api', 'get', api_name]
        if api_version:
            cmd.extend(['-v', api_version])
        cmd.extend(['-o', 'json'])

        result = self._run_command(cmd)
        if not result:
            return None

        try:
            return json.loads(result)
        except json.JSONDecodeError:
            print(f"✗ Erro ao decodificar JSON da API {api_name}")
            return None

    def get_application_apis(self, app_name):
        """Obtém APIs associadas a uma aplicação"""
        result = self._run_command(['app', 'get', app_name, '-o', 'json'])
        if not result:
            return []

        try:
            app_data = json.loads(result)
            return app_data.get('apis', []) if app_data else []
        except json.JSONDecodeError:
            print(f"✗ Erro ao decodificar JSON da aplicação {app_name}")
            return []

    def extract_swagger_endpoints(self, swagger_spec):
        """Extrai endpoints do Swagger/OpenAPI spec"""
        endpoints = []

        if not swagger_spec or 'paths' not in swagger_spec:
            return endpoints

        base_path = swagger_spec.get('basePath', '')

        for path, path_methods in swagger_spec['paths'].items():
            for method, method_details in path_methods.items():
                if method.lower() in ['get', 'post', 'put', 'delete', 'patch', 'options', 'head']:
                    endpoint = {
                        'method': method.upper(),
                        'path': path,
                        'full_path': f"{base_path}{path}",
                        'summary': method_details.get('summary', ''),
                        'description': method_details.get('description', ''),
                        'operationId': method_details.get('operationId', ''),
                        'parameters': method_details.get('parameters', []),
                        'responses': method_details.get('responses', {}),
                        'tags': method_details.get('tags', [])
                    }
                    endpoints.append(endpoint)

        return endpoints

    def extract_api_info(self, application_name=None):
        """Extrai informações completas de APIs e endpoints"""
        print(f"🔍 Iniciando extração usando apimctl")

        # Obter aplicações
        applications = self.get_applications()
        if not applications:
            print("⚠ Nenhuma aplicação encontrada")
            return None

        # Filtrar por aplicação específica se fornecida
        if application_name:
            applications = [app for app in applications
                          if app.get('name', '').lower() == application_name.lower()]
            if not applications:
                print(f"✗ Aplicação '{application_name}' não encontrada")
                return None

        # Obter todas as APIs disponíveis
        all_apis = self.get_apis()

        result = {
            "timestamp": datetime.now().isoformat(),
            "extractor": "apimctl",
            "applications": []
        }

        for app in applications:
            app_name = app.get('name', '')
            print(f"\n📱 Processando aplicação: {app_name}")

            app_info = {
                "name": app_name,
                "id": app.get('id', ''),
                "description": app.get('description', ''),
                "state": app.get('state', ''),
                "apis": []
            }

            # Obter APIs da aplicação
            app_apis = self.get_application_apis(app_name)

            for api_ref in app_apis:
                api_name = api_ref.get('name', api_ref.get('apiName', ''))
                api_version = api_ref.get('version', '1.0.0')

                print(f"  📋 Processando API: {api_name} v{api_version}")

                # Obter detalhes completos da API
                api_details = self.get_api_details(api_name, api_version)
                if not api_details:
                    continue

                # Extrair endpoints do Swagger
                swagger_spec = api_details.get('swagger', api_details.get('openapi', {}))
                endpoints = self.extract_swagger_endpoints(swagger_spec)

                api_info = {
                    "name": api_name,
                    "version": api_version,
                    "id": api_details.get('id', ''),
                    "description": api_details.get('description', ''),
                    "state": api_details.get('state', ''),
                    "basePath": swagger_spec.get('basePath', ''),
                    "host": swagger_spec.get('host', ''),
                    "schemes": swagger_spec.get('schemes', []),
                    "endpoints": endpoints
                }

                app_info["apis"].append(api_info)
                print(f"    ✓ {len(endpoints)} endpoints encontrados")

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
                    'Aplicação', 'API', 'Versão', 'Host', 'Base Path',
                    'Método HTTP', 'Endpoint', 'Caminho Completo',
                    'Resumo', 'Descrição', 'Tags'
                ])

                # Dados
                for app in data.get('applications', []):
                    for api in app.get('apis', []):
                        for endpoint in api.get('endpoints', []):
                            full_url = f"{api.get('host', '')}{endpoint['full_path']}"
                            writer.writerow([
                                app['name'],
                                api['name'],
                                api['version'],
                                api.get('host', ''),
                                api.get('basePath', ''),
                                endpoint['method'],
                                endpoint['path'],
                                full_url,
                                endpoint['summary'],
                                endpoint['description'],
                                ', '.join(endpoint['tags'])
                            ])

            print(f"✓ Dados salvos em: {filename}")
        except Exception as e:
            print(f"✗ Erro ao salvar arquivo CSV: {e}")

    def print_summary(self, data):
        """Imprime resumo dos dados extraídos"""
        if not data:
            return

        print(f"\n📊 RESUMO DA EXTRAÇÃO (apimctl)")
        print(f"{'='*50}")
        print(f"Timestamp: {data['timestamp']}")
        print(f"Total de aplicações: {len(data['applications'])}")

        total_apis = sum(len(app['apis']) for app in data['applications'])
        total_endpoints = sum(
            len(api['endpoints']) for app in data['applications']
            for api in app['apis']
        )

        print(f"Total de APIs: {total_apis}")
        print(f"Total de endpoints: {total_endpoints}")

        print(f"\n📱 DETALHES POR APLICAÇÃO:")
        for app in data['applications']:
            print(f"\n  {app['name']} (Estado: {app['state']})")
            for api in app['apis']:
                host_info = f" @ {api['host']}" if api.get('host') else ""
                print(f"    📋 {api['name']} v{api['version']}{host_info} - {len(api['endpoints'])} endpoints")
                for endpoint in api['endpoints']:
                    tags = f" [{', '.join(endpoint['tags'])}]" if endpoint['tags'] else ""
                    full_url = f"{api.get('host', '')}{endpoint['full_path']}"
                    print(f"      {endpoint['method']:8} {full_url}{tags}")


def main():
    parser = argparse.ArgumentParser(
        description='Extrai APIs e endpoints usando apimctl CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python apimctl_extractor.py -host https://apim.empresa.com:8075 -u admin -p admin123
  python apimctl_extractor.py -host https://apim.empresa.com:8075 -u admin -p admin123 -app "MinhaApp"
  python apimctl_extractor.py --apimctl-path ./apimctl_darwin_amd64 -host https://apim.empresa.com:8075 -u admin -p admin123
        """
    )

    parser.add_argument('--apimctl-path',
                       help='Caminho para o executável apimctl')
    parser.add_argument('-host', '--apim-host', required=True,
                       help='URL do API Manager')
    parser.add_argument('-u', '--username', required=True,
                       help='Nome de usuário do APIM')
    parser.add_argument('-p', '--password', required=True,
                       help='Senha do usuário')
    parser.add_argument('-org', '--organization',
                       help='Nome da organização')
    parser.add_argument('-app', '--application',
                       help='Nome da aplicação específica')
    parser.add_argument('-o', '--output', default='apim_apis_apimctl',
                       help='Nome base dos arquivos de saída')
    parser.add_argument('--format', choices=['json', 'csv', 'both'], default='both',
                       help='Formato de saída')
    parser.add_argument('--no-summary', action='store_true',
                       help='Não exibir resumo no console')

    args = parser.parse_args()

    try:
        # Criar instância do extrator
        extractor = APIMCTLExtractor(apimctl_path=args.apimctl_path)

        # Configurar ambiente
        if not extractor.setup_environment(
            host=args.apim_host,
            username=args.username,
            password=args.password,
            organization=args.organization
        ):
            print("✗ Falha na configuração do ambiente")
            sys.exit(1)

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

    except FileNotFoundError as e:
        print(f"✗ {e}")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Erro inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
