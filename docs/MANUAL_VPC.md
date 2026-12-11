# MANUAL DE AUTOMAÇÃO DE PORTAS H (VPC) NO CISCO ACI

Este manual documenta os scripts Python desenvolvidos para automatizar o ciclo de vida de **portas H (infraHPortS)** dentro de Access Port Profiles no Cisco ACI, comumente usadas para configuração de **vPC (Virtual Port Channel)** em leaf switches. Permite criação de portas com bloco de portas (`infraPortBlk`) e associação a Access Base Group (`infraRsAccBaseGrp`), além da exclusão, suportando execução via linha de comando (CLI) ou arquivos de configuração (CSV/TXT).

---

## 1. Estrutura de Scripts na Pasta `VPC`

- **`create-vpc-port-prod.py`**: Cria uma porta H dentro de um Access Port Profile, com bloco de portas e associação opcional a Access Base Group.
- **`delete-vpc-port-prod.py`**: Exclui uma porta H do Access Port Profile.

---

## 2. Modelo REST API (API Inspector)

Endpoint: `POST https://<APIC>/api/node/mo/uni/infra/accportprof-<PROFILE>/hports-<PORTA>-typ-range.json`

Payload de exemplo (baseado no API Inspector):

```json
{
  "infraHPortS": {
    "attributes": {
      "dn": "uni/infra/accportprof-VPC-LEAF225-226-IntP/hports-Port14-typ-range",
      "name": "Port14",
      "rn": "hports-Port14-typ-range",
      "status": "created,modified"
    },
    "children": [
      {
        "infraPortBlk": {
          "attributes": {
            "dn": "uni/infra/accportprof-VPC-LEAF225-226-IntP/hports-Port14-typ-range/portblk-block2",
            "fromPort": "14",
            "toPort": "14",
            "name": "block2",
            "rn": "portblk-block2",
            "status": "created,modified"
          },
          "children": []
        }
      },
      {
        "infraRsAccBaseGrp": {
          "attributes": {
            "tDn": "uni/infra/funcprof/accbundle-VPC-ATMA",
            "status": "created,modified"
          },
          "children": []
        }
      }
    ]
  }
}
```

Resposta de sucesso: `{"totalCount":"0","imdata":[]}`

---

## 3. Como Utilizar

Todos os scripts aceitam duas formas de entrada: **Parâmetros via CLI** ou **Arquivo CSV**.

### A. Criação de Porta H (VPC)

#### Via CLI (mínimo):
```bash
python3 "VPC/create-vpc-port-prod.py" \
  --acc-port-prof VPC-LEAF225-226-IntP \
  --h-port-name Port14 \
  --from-port 14 \
  --to-port 14
```

#### Via CLI (completo):
```bash
python3 "VPC/create-vpc-port-prod.py" \
  --acc-port-prof VPC-LEAF225-226-IntP \
  --h-port-name Port14 \
  --from-port 14 \
  --to-port 14 \
  --port-block-name block2 \
  --acc-base-grp uni/infra/funcprof/accbundle-VPC-ATMA
```

#### Via CSV (`VPC/vpc_input.txt`):
```csv
ACC_PORT_PROF,H_PORT_NAME,FROM_PORT,TO_PORT,PORT_BLOCK_NAME,ACC_BASE_GRP
VPC-LEAF225-226-IntP,Port14,14,14,block2,uni/infra/funcprof/accbundle-VPC-ATMA
```

```bash
python3 "VPC/create-vpc-port-prod.py" --arquivo "VPC/vpc_input.txt"
```

---

### B. Deleção de Porta H (VPC)

#### Via CLI:
```bash
python3 "VPC/delete-vpc-port-prod.py" \
  --acc-port-prof VPC-LEAF225-226-IntP \
  --h-port-name Port14
```

#### Via CSV (`VPC/vpc_delete.txt`):
```csv
ACC_PORT_PROF,H_PORT_NAME
VPC-LEAF225-226-IntP,Port14
```

```bash
python3 "VPC/delete-vpc-port-prod.py" --arquivo "VPC/vpc_delete.txt"
```

---

## 4. Autenticação

- Caso os argumentos `--user` ou `--pass` não sejam informados, o script solicitará interativamente as credenciais de acesso ao APIC.
- Comunicação via HTTPS REST API utilizando tokens de sessão (Cookies).
- Por padrão, aponta para o IP `172.30.104.5` (alterável com `--apic`).

---

## 5. Parâmetros Disponíveis (Criação)

| Parâmetro | Descrição | Obrigatório |
|-----------|-----------|-------------|
| `--acc-port-prof` | Nome do Access Port Profile | Sim |
| `--h-port-name` | Nome da porta H (ex: Port14) | Sim |
| `--from-port` | Porta inicial do bloco | Sim |
| `--to-port` | Porta final do bloco | Sim |
| `--port-block-name` | Nome do bloco de portas (padrão: block1) | Não |
| `--acc-base-grp` | DN do Access Base Group para associar (infraRsAccBaseGrp) | Não |
| `--apic` | IP do APIC (padrão: 172.30.104.5) | Não |
| `--user` | Usuário do APIC | Não |
| `--pass` | Senha do APIC | Não |
