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
            "ACC_PORT_PROF": r.get("ACC_PORT_PROF"),
            "H_PORT_NAME": r.get("H_PORT_NAME"),
            "FROM_PORT": r.get("FROM_PORT"),
            "TO_PORT": r.get("TO_PORT"),
            "PORT_BLOCK_NAME": r.get("PORT_BLOCK_NAME", "block1"),
            "ACC_BASE_GRP": r.get("ACC_BASE_GRP", ""),
        }

def parse_args():
    parser = argparse.ArgumentParser(description="Criação de porta trunk (H) no Access Port Profile do Cisco ACI (via CLI ou CSV)")
    parser.add_argument("--arquivo", help="Caminho para arquivo CSV com variáveis")
    parser.add_argument("--acc-port-prof", help="Nome do Access Port Profile (ex: LEAF225-IntP)")
    parser.add_argument("--h-port-name", help="Nome da porta trunk (ex: Port13)")
    parser.add_argument("--from-port", help="Porta inicial do bloco (ex: 13)")
    parser.add_argument("--to-port", help="Porta final do bloco (ex: 13)")
    parser.add_argument("--port-block-name", help="Nome do bloco de portas (ex: block2)", default="block1")
    parser.add_argument("--acc-base-grp", help="DN do Access Port Group para associar (ex: uni/infra/funcprof/accportgrp-BR1DH1GB23RVVDCP13-DVS3-ONBOARD3)")
    parser.add_argument("--apic", default=DEFAULT_APIC_IP, help="IP do APIC")
    parser.add_argument("--user", default=None, help="Usuário do APIC")
    parser.add_argument("--pass", dest="password", default=None, help="Senha do APIC")
    return parser.parse_args()

def get_config(args):
    if args.arquivo:
        print(f"📄 Lendo configurações do arquivo: {args.arquivo}")
        cfg = load_vars_from_csv(args.arquivo)
    else:
        if not args.acc_port_prof or not args.h_port_name or not args.from_port or not args.to_port:
            print("❌ Erro: --acc-port-prof, --h-port-name, --from-port e --to-port são obrigatórios se não usar --arquivo.")
            sys.exit(1)
        cfg = {
            "ACC_PORT_PROF": args.acc_port_prof,
            "H_PORT_NAME": args.h_port_name,
            "FROM_PORT": args.from_port,
            "TO_PORT": args.to_port,
            "PORT_BLOCK_NAME": args.port_block_name or "block1",
            "ACC_BASE_GRP": args.acc_base_grp or "",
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
    children = []

    port_blk_rn = f"portblk-{cfg['PORT_BLOCK_NAME']}"
    children.append({
        "infraPortBlk": {
            "attributes": {
                "dn": f"uni/infra/accportprof-{cfg['ACC_PORT_PROF']}/hports-{cfg['H_PORT_NAME']}-typ-range/{port_blk_rn}",
                "fromPort": cfg["FROM_PORT"],
                "toPort": cfg["TO_PORT"],
                "name": cfg["PORT_BLOCK_NAME"],
                "rn": port_blk_rn,
                "status": "created,modified"
            },
            "children": []
        }
    })

    if cfg.get("ACC_BASE_GRP"):
        children.append({
            "infraRsAccBaseGrp": {
                "attributes": {
                    "tDn": cfg["ACC_BASE_GRP"],
                    "status": "created,modified"
                },
                "children": []
            }
        })

    return children

def criar_trunk_port(cfg, cookies):
    apic_ip = cfg["APIC_IP"]
    acc_port_prof = cfg["ACC_PORT_PROF"]
    h_port_name = cfg["H_PORT_NAME"]

    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    url = f"https://{apic_ip}/api/node/mo/uni/infra/accportprof-{acc_port_prof}/hports-{h_port_name}-typ-range.json"

    payload = {
        "infraHPortS": {
            "attributes": {
                "dn": f"uni/infra/accportprof-{acc_port_prof}/hports-{h_port_name}-typ-range",
                "name": h_port_name,
                "rn": f"hports-{h_port_name}-typ-range",
                "status": "created,modified"
            },
            "children": montar_children(cfg)
        }
    }

    print(f"🚀 Criando porta trunk '{h_port_name}' no profile '{acc_port_prof}'...")
    try:
        r = requests.post(url, json=payload, headers=headers, cookies=cookies, verify=False, timeout=15)
        r.raise_for_status()
        print(f"✅ Porta trunk '{h_port_name}' criada com sucesso!")
    except requests.exceptions.HTTPError as e:
        print(f"❌ Erro HTTP ao criar porta trunk: {e}")
        try:
            print(f"Resposta APIC: {json.dumps(r.json(), indent=4)}")
        except Exception:
            print(f"Resposta texto: {r.text}")
        sys.exit(1)

def main():
    args = parse_args()
    cfg = get_config(args)
    cookies = login(cfg["APIC_IP"], cfg["USERNAME"], cfg["PASSWORD"])
    criar_trunk_port(cfg, cookies)

if __name__ == "__main__":
    main()
