#!/usr/bin/env python3
"""
Script de teste de conectividade com Axway API Manager
Autor: Analista de Integração
Descrição: Testa a conectividade e autenticação com o APIM antes de executar extrações completas
"""

import requests
import sys
import argparse
from urllib3.packages.urllib3.exceptions import InsecureRequestWarning

# Desabilitar warnings de SSL para ambientes de desenvolvimento
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

def test_connection(host, username, password, timeout=10):
    """
    Testa conectividade básica com o APIM

    Args:
        host (str): URL do API Manager
        username (str): Nome de usuário
        password (str): Senha
        timeout (int): Timeout da conexão em segundos

    Returns:
        dict: Resultado do teste
    """
    result = {
        "success": False,
        "tests": {
            "connectivity": False,
            "authentication": False,
            "api_access": False
        },
        "details": {},
        "errors": []
    }

    session = requests.Session()
    session.verify = False
    session.timeout = timeout

    print(f"🔧 Testando conectividade com: {host}")
    print("=" * 60)

    # Teste 1: Conectividade básica
    print("1️⃣ Testando conectividade básica...")
    try:
        response = session.get(f"{host}/healthcheck", timeout=timeout)
        if response.status_code == 200:
            result["tests"]["connectivity"] = True
            print("   ✅ Conectividade OK")
        else:
            # Alguns ambientes não têm healthcheck, tentar endpoint alternativo
            response = session.get(f"{host}/api/portal/v1.3", timeout=timeout)
            if response.status_code in [200, 401, 403]:
                result["tests"]["connectivity"] = True
                print("   ✅ Conectividade OK (via API portal)")
            else:
                result["errors"].append(f"Conectividade falhou - Status: {response.status_code}")
                print(f"   ❌ Conectividade falhou - Status: {response.status_code}")

    except requests.exceptions.Timeout:
        result["errors"].append(f"Timeout de conexão ({timeout}s)")
        print(f"   ❌ Timeout de conexão ({timeout}s)")

    except requests.exceptions.ConnectionError as e:
        result["errors"].append(f"Erro de conexão: {str(e)}")
        print(f"   ❌ Erro de conexão: {str(e)}")

    except Exception as e:
        result["errors"].append(f"Erro inesperado: {str(e)}")
        print(f"   ❌ Erro inesperado: {str(e)}")

    if not result["tests"]["connectivity"]:
        return result

    # Teste 2: Autenticação
    print("\n2️⃣ Testando autenticação...")
    try:
        login_url = f"{host}/api/portal/v1.3/login"
        login_data = {
            "username": username,
            "password": password
        }

        response = session.post(login_url, json=login_data, timeout=timeout)

        if response.status_code == 200:
            result["tests"]["authentication"] = True
            print("   ✅ Autenticação bem-sucedida")

            # Extrair informações do usuário se disponível
            try:
                user_info = response.json()
                if isinstance(user_info, dict):
                    result["details"]["user"] = {
                        "name": user_info.get("name", username),
                        "email": user_info.get("email", ""),
                        "role": user_info.get("role", ""),
                        "organization": user_info.get("organizationName", "")
                    }
                    print(f"   ℹ️ Usuário: {result['details']['user']['name']}")
                    if result["details"]["user"]["organization"]:
                        print(f"   ℹ️ Organização: {result['details']['user']['organization']}")
            except:
                pass  # Informações extras, não críticas

        elif response.status_code == 401:
            result["errors"].append("Credenciais inválidas")
            print("   ❌ Credenciais inválidas")

        elif response.status_code == 403:
            result["errors"].append("Usuário sem permissão de acesso")
            print("   ❌ Usuário sem permissão de acesso")

        else:
            result["errors"].append(f"Falha na autenticação - Status: {response.status_code}")
            print(f"   ❌ Falha na autenticação - Status: {response.status_code}")
            try:
                error_detail = response.json()
                if "message" in error_detail:
                    print(f"   ℹ️ Detalhes: {error_detail['message']}")
            except:
                pass

    except Exception as e:
        result["errors"].append(f"Erro na autenticação: {str(e)}")
        print(f"   ❌ Erro na autenticação: {str(e)}")

    if not result["tests"]["authentication"]:
        return result

    # Teste 3: Acesso às APIs de gerenciamento
    print("\n3️⃣ Testando acesso às APIs...")

    test_endpoints = [
        ("/api/portal/v1.3/organizations", "Organizações"),
        ("/api/portal/v1.3/applications", "Aplicações"),
        ("/api/portal/v1.3/apirepo", "Repositório de APIs")
    ]

    api_results = {}

    for endpoint, description in test_endpoints:
        try:
            response = session.get(f"{host}{endpoint}", timeout=timeout)
            if response.status_code == 200:
                try:
                    data = response.json()
                    count = len(data) if isinstance(data, list) else 1
                    api_results[description] = {"status": "OK", "count": count}
                    print(f"   ✅ {description}: {count} item(s)")
                except:
                    api_results[description] = {"status": "OK", "count": "N/A"}
                    print(f"   ✅ {description}: Acesso OK")

            elif response.status_code == 403:
                api_results[description] = {"status": "Sem permissão", "count": 0}
                print(f"   ⚠️ {description}: Sem permissão")

            else:
                api_results[description] = {"status": f"Erro {response.status_code}", "count": 0}
                print(f"   ❌ {description}: Status {response.status_code}")

        except Exception as e:
            api_results[description] = {"status": f"Erro: {str(e)}", "count": 0}
            print(f"   ❌ {description}: {str(e)}")

    result["details"]["api_access"] = api_results

    # Se pelo menos um endpoint de API funcionou, considerar sucesso
    if any(api["status"] == "OK" for api in api_results.values()):
        result["tests"]["api_access"] = True

    # Resultado final
    result["success"] = all(result["tests"].values())

    return result

def print_summary(result):
    """Imprime resumo do teste"""
    print("\n" + "=" * 60)
    print("📊 RESUMO DOS TESTES")
    print("=" * 60)

    status_icon = "✅" if result["success"] else "❌"
    print(f"{status_icon} Status Geral: {'SUCESSO' if result['success'] else 'FALHA'}")

    print(f"\n🔍 Detalhes dos Testes:")
    for test_name, status in result["tests"].items():
        icon = "✅" if status else "❌"
        name_formatted = test_name.replace("_", " ").title()
        print(f"   {icon} {name_formatted}: {'OK' if status else 'FALHA'}")

    if result["details"].get("user"):
        user = result["details"]["user"]
        print(f"\n👤 Informações do Usuário:")
        print(f"   Nome: {user['name']}")
        if user["email"]:
            print(f"   Email: {user['email']}")
        if user["organization"]:
            print(f"   Organização: {user['organization']}")

    if result["details"].get("api_access"):
        print(f"\n🔌 Acesso às APIs:")
        for api_name, api_info in result["details"]["api_access"].items():
            status_text = api_info["status"]
            if api_info["count"] and api_info["count"] != "N/A":
                status_text += f" ({api_info['count']} item(s))"
            print(f"   {api_name}: {status_text}")

    if result["errors"]:
        print(f"\n🚨 Erros Encontrados:")
        for i, error in enumerate(result["errors"], 1):
            print(f"   {i}. {error}")

    if result["success"]:
        print(f"\n🎉 Conexão configurada corretamente!")
        print(f"   Você pode executar os scripts de extração.")
    else:
        print(f"\n🔧 Ações Recomendadas:")
        if not result["tests"]["connectivity"]:
            print(f"   - Verifique a URL do APIM")
            print(f"   - Confirme que o serviço está rodando")
            print(f"   - Verifique conectividade de rede")
        elif not result["tests"]["authentication"]:
            print(f"   - Verifique usuário e senha")
            print(f"   - Confirme se o usuário está ativo")
        elif not result["tests"]["api_access"]:
            print(f"   - Verifique permissões do usuário")
            print(f"   - Entre em contato com administrador do APIM")

def main():
    parser = argparse.ArgumentParser(
        description='Teste de conectividade com Axway API Manager',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python test_connection.py -host https://apim.empresa.com:8075 -u admin -p admin123
  python test_connection.py -host https://apim.empresa.com:8075 -u admin -p admin123 -t 30
        """
    )

    parser.add_argument('-host', '--apim-host', required=True,
                       help='URL do API Manager (ex: https://apim.empresa.com:8075)')
    parser.add_argument('-u', '--username', required=True,
                       help='Nome de usuário do APIM')
    parser.add_argument('-p', '--password', required=True,
                       help='Senha do usuário')
    parser.add_argument('-t', '--timeout', type=int, default=10,
                       help='Timeout das conexões em segundos (padrão: 10)')
    parser.add_argument('--json', action='store_true',
                       help='Saída em formato JSON')

    args = parser.parse_args()

    # Executar testes
    result = test_connection(
        host=args.apim_host.rstrip('/'),
        username=args.username,
        password=args.password,
        timeout=args.timeout
    )

    if args.json:
        import json
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print_summary(result)

    # Exit code baseado no resultado
    sys.exit(0 if result["success"] else 1)

if __name__ == "__main__":
    main()
