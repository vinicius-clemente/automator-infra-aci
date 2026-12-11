import argparse
import csv
import json
import os
import sys
import getpass
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

DEFAULT_APIC_IP = "172.30.104.5"

def load_vars_from_csv(csv_file):
    if not os.path.exists(csv_file):
        print(f"❌ Arquivo CSV não encontrado: {csv_file}")
        sys.exit(1)
    with open(csv_file, newline="", encoding="utf-8") as f:
        lines = [line for line in f if not line.lstrip().startswith("#")]
        reader = csv.DictReader(lines)
        rows = list(reader)
        if len(rows) != 1:
            raise ValueError("O CSV deve conter exatamente 1 linha de dados válida")
        r = {k: (v or "").strip() for k, v in rows[0].items()}
        return {
            "PG_NAME": r.get("PG_NAME"),
            "AEP_NAME": r.get("AEP_NAME", ""),
            "L2_IF_POL": r.get("L2_IF_POL", ""),
            "MCP_IF_POL": r.get("MCP_IF_POL", ""),
            "CDP_IF_POL": r.get("CDP_IF_POL", ""),
            "H_IF_POL": r.get("H_IF_POL", ""),
            "LLDP_IF_POL": r.get("LLDP_IF_POL", ""),
        }

def parse_args():
    parser = argparse.ArgumentParser(description="Criação de Access Port Policy Group no Cisco ACI (via CLI ou CSV)")
    parser.add_argument("--arquivo", help="Caminho para arquivo CSV com variáveis")
    parser.add_argument("--pg-name", help="Nome do Access Port Policy Group (ex: TESTE-PYHON)")
    parser.add_argument("--aep-name", help="Nome do AEP para associar (opcional)")
    parser.add_argument("--l2-if-pol", help="Nome da L2 Interface Policy (opcional)")
    parser.add_argument("--mcp-if-pol", help="Nome da MCP Interface Policy (opcional)")
    parser.add_argument("--cdp-if-pol", help="Nome da CDP Interface Policy (opcional)")
    parser.add_argument("--h-if-pol", help="Nome da Fabric H Interface Policy (opcional)")
    parser.add_argument("--lldp-if-pol", help="Nome da LLDP Interface Policy (opcional)")
    parser.add_argument("--apic", default=DEFAULT_APIC_IP, help="IP do APIC")
    parser.add_argument("--user", default=None, help="Usuário do APIC")
    parser.add_argument("--pass", dest="password", default=None, help="Senha do APIC")
    return parser.parse_args()

def get_config(args):
    if args.arquivo:
        print(f"📄 Lendo configurações do arquivo: {args.arquivo}")
        cfg = load_vars_from_csv(args.arquivo)
    else:
        if not args.pg_name:
            print("❌ Erro: O argumento --pg-name é obrigatório se não usar --arquivo.")
            sys.exit(1)
        cfg = {
            "PG_NAME": args.pg_name,
            "AEP_NAME": args.aep_name or "",
            "L2_IF_POL": args.l2_if_pol or "",
            "MCP_IF_POL": args.mcp_if_pol or "",
            "CDP_IF_POL": args.cdp_if_pol or "",
            "H_IF_POL": args.h_if_pol or "",
            "LLDP_IF_POL": args.lldp_if_pol or "",
        }

    user = args.user
    password = args.password
    if not user:
        user = input("Usuário APIC: ").strip()
        while not user:
            user = input("Usuário APIC (obrigatório): ").strip()
    if not password:
        password = getpass.getpass("Senha APIC: ")

    cfg["APIC_IP"] = args.apic
    cfg["USERNAME"] = user
    cfg["PASSWORD"] = password
    return cfg

def login(apic_ip, username, password):
    login_url = f"https://{apic_ip}/api/aaaLogin.json"
    payload = {"aaaUser": {"attributes": {"name": username, "pwd": password}}}
    print(f"🔑 Autenticando em https://{apic_ip}...")
    try:
        r = requests.post(login_url, json=payload, verify=False, timeout=10)
        r.raise_for_status()
        print("✅ Autenticação realizada com sucesso.")
        return r.cookies
    except requests.RequestException as e:
        print(f"❌ Erro na autenticação: {e}")
        sys.exit(1)

def montar_children(cfg):
    """Constrói a lista de children (associações de policies) para o policy group."""
    children = []

    if cfg.get("AEP_NAME"):
        children.append({
            "infraRsAttEntP": {
                "attributes": {
                    "tDn": f"uni/infra/attentp-{cfg['AEP_NAME']}",
                    "status": "created,modified"
                },
                "children": []
            }
        })

    if cfg.get("L2_IF_POL"):
        children.append({
            "infraRsL2IfPol": {
                "attributes": {
                    "tnL2IfPolName": cfg["L2_IF_POL"],
                    "status": "created,modified"
                },
                "children": []
            }
        })

    if cfg.get("MCP_IF_POL"):
        children.append({
            "infraRsMcpIfPol": {
                "attributes": {
                    "tnMcpIfPolName": cfg["MCP_IF_POL"],
                    "status": "created,modified"
                },
                "children": []
            }
        })

    if cfg.get("CDP_IF_POL"):
        children.append({
            "infraRsCdpIfPol": {
                "attributes": {
                    "tnCdpIfPolName": cfg["CDP_IF_POL"],
                    "status": "created,modified"
                },
                "children": []
            }
        })

    if cfg.get("H_IF_POL"):
        children.append({
            "infraRsHIfPol": {
                "attributes": {
                    "tnFabricHIfPolName": cfg["H_IF_POL"],
                    "status": "created,modified"
                },
                "children": []
            }
        })

    if cfg.get("LLDP_IF_POL"):
        children.append({
            "infraRsLldpIfPol": {
                "attributes": {
                    "tnLldpIfPolName": cfg["LLDP_IF_POL"],
                    "status": "created,modified"
                },
                "children": []
            }
        })

    return children

def criar_policy_group(cfg, cookies):
    apic_ip = cfg["APIC_IP"]
    pg_name = cfg["PG_NAME"]

    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    url = f"https://{apic_ip}/api/node/mo/uni/infra/funcprof/accportgrp-{pg_name}.json"

    payload = {
        "infraAccPortGrp": {
            "attributes": {
                "dn": f"uni/infra/funcprof/accportgrp-{pg_name}",
                "name": pg_name,
                "rn": f"accportgrp-{pg_name}",
                "status": "created"
            },
            "children": montar_children(cfg)
        }
    }

    print(f"🚀 Criando Access Port Policy Group '{pg_name}'...")
    try:
        r = requests.post(url, json=payload, headers=headers, cookies=cookies, verify=False, timeout=15)
        r.raise_for_status()
        print(f"✅ Access Port Policy Group '{pg_name}' criado com sucesso!")
    except requests.exceptions.HTTPError as e:
        print(f"❌ Erro HTTP ao criar Access Port Policy Group: {e}")
        try:
            print(f"Resposta APIC: {json.dumps(r.json(), indent=4)}")
        except Exception:
            print(f"Resposta texto: {r.text}")
        sys.exit(1)

def main():
    args = parse_args()
    cfg = get_config(args)
    cookies = login(cfg["APIC_IP"], cfg["USERNAME"], cfg["PASSWORD"])
    criar_policy_group(cfg, cookies)

if __name__ == "__main__":
    main()
