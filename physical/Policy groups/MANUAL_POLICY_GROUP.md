# MANUAL DE AUTOMAÇÃO DE ACCESS PORT POLICY GROUPS NO CISCO ACI

Este manual documenta os scripts Python desenvolvidos para automatizar o ciclo de vida de **Access Port Policy Groups** (Policy Groups de Porta de Acesso) no Cisco ACI, permitindo a criação simples com associação opcional a **AEP (Access Edge Policy)** e políticas de interface (L2, MCP, CDP, H, LLDP), além da exclusão de policy groups, suportando execução via linha de comando (CLI) ou arquivos de configuração (CSV/TXT).

---

## 1. Estrutura de Scripts na Pasta `Policy groups`

- **`create-policy-group-prod.py`**: Criação de um Access Port Policy Group, com associação opcional a um AEP e políticas de interface.
- **`delete-policy-group-prod.py`**: Exclusão de um Access Port Policy Group.

---

## 2. Modelo REST API (API Inspector)

Endpoint: `POST https://<APIC>/api/node/mo/uni/infra/funcprof/accportgrp-<NOME>.json`

Payload de exemplo (baseado no API Inspector):

```json
{
  "infraAccPortGrp": {
    "attributes": {
      "dn": "uni/infra/funcprof/accportgrp-TESTE-PYHON",
      "name": "TESTE-PYHON",
      "rn": "accportgrp-TESTE-PYHON",
      "status": "created"
    },
    "children": [
      {
        "infraRsAttEntP": {
          "attributes": {
            "tDn": "uni/infra/attentp-INFRAGOV-DVS-2_VDC-VXLAN-AEP",
            "status": "created,modified"
          },
          "children": []
        }
      },
      {
        "infraRsL2IfPol": {
          "attributes": {
            "tnL2IfPolName": "Port-Local-VLAN-Scope",
            "status": "created,modified"
          },
          "children": []
        }
      },
      {
        "infraRsMcpIfPol": {
          "attributes": {
            "tnMcpIfPolName": "MCP_ENABLE",
            "status": "created,modified"
          },
          "children": []
        }
      },
      {
        "infraRsCdpIfPol": {
          "attributes": {
            "tnCdpIfPolName": "CDP_ENABLE",
            "status": "created,modified"
          },
          "children": []
        }
      },
      {
        "infraRsHIfPol": {
          "attributes": {
            "tnFabricHIfPolName": "10GB",
            "status": "created,modified"
          },
          "children": []
        }
      },
      {
        "infraRsLldpIfPol": {
          "attributes": {
            "tnLldpIfPolName": "LLDP_ENABLE",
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

### A. Criação Simples de Access Port Policy Group

#### Via CLI (apenas nome):
```bash
python3 "Policy groups/create-policy-group-prod.py" --pg-name TESTE-PYHON
```

#### Via CLI (com AEP e políticas):
```bash
python3 "Policy groups/create-policy-group-prod.py" \
  --pg-name TESTE-PYHON \
  --aep-name INFRAGOV-DVS-2_VDC-VXLAN-AEP \
  --l2-if-pol Port-Local-VLAN-Scope \
  --mcp-if-pol MCP_ENABLE \
  --cdp-if-pol CDP_ENABLE \
  --h-if-pol 10GB \
  --lldp-if-pol LLDP_ENABLE
```

#### Via CSV (`Policy groups/policygroup_input.txt`):
```csv
PG_NAME,AEP_NAME,L2_IF_POL,MCP_IF_POL,CDP_IF_POL,H_IF_POL,LLDP_IF_POL
TESTE-PYHON,INFRAGOV-DVS-2_VDC-VXLAN-AEP,Port-Local-VLAN-Scope,MCP_ENABLE,CDP_ENABLE,10GB,LLDP_ENABLE
```

```bash
python3 "Policy groups/create-policy-group-prod.py" --arquivo "Policy groups/policygroup_input.txt"
```

---

### B. Deleção de Access Port Policy Group

#### Via CLI:
```bash
python3 "Policy groups/delete-policy-group-prod.py" --pg-name TESTE-PYHON
```

#### Via CSV:
```csv
PG_NAME
TESTE-PYHON
```

```bash
python3 "Policy groups/delete-policy-group-prod.py" --arquivo "Policy groups/input_delete.csv"
```

---

## 4. Autenticação

- Caso os argumentos `--user` ou `--pass` não sejam informados, o script solicitará interativamente as credenciais de acesso ao APIC.
- Comunicação via HTTPS REST API utilizando tokens de sessão (Cookies).
- Por padrão, o aponta para o IP `172.30.104.5` (alterável com `--apic`).

---

## 5. Parâmetros Disponíveis (Criação)

| Parâmetro | Descrição | Obrigatório |
|-----------|-----------|-------------|
| `--pg-name` | Nome do Access Port Policy Group | Sim |
| `--aep-name` | Nome do AEP para associar (infraRsAttEntP) | Não |
| `--l2-if-pol` | Nome da L2 Interface Policy (infraRsL2IfPol) | Não |
| `--mcp-if-pol` | Nome da MCP Interface Policy (infraRsMcpIfPol) | Não |
| `--cdp-if-pol` | Nome da CDP Interface Policy (infraRsCdpIfPol) | Não |
| `--h-if-pol` | Nome da Fabric H Interface Policy (infraRsHIfPol) | Não |
| `--lldp-if-pol` | Nome da LLDP Interface Policy (infraRsLldpIfPol) | Não |
| `--apic` | IP do APIC (padrão: 172.30.104.5) | Não |
| `--user` | Usuário do APIC | Não |
| `--pass` | Senha do APIC | Não |
