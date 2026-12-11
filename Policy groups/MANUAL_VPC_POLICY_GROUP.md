# MANUAL DE AUTOMAÇÃO DE ACCESS PORT BUNDLE GROUP (VPC) NO CISCO ACI

Este manual documenta os scripts Python desenvolvidos para automatizar o ciclo de vida de **Access Port Bundle Groups** (infraAccBndlGrp), utilizados para configuração de **vPC (Virtual Port Channel)** no Cisco ACI. Permite criação de bundle groups com associação opcional a **AEP** e políticas de interface (MCP, CDP, H, LLDP, LACP), além da exclusão, suportando execução via linha de comando (CLI) ou arquivos de configuração (CSV/TXT).

---

## 1. Estrutura de Scripts na Pasta `Policy groups`

- **`create-vpc-policy-group-prod.py`**: Criação de Access Port Bundle Group (VPC) com associações opcionais.
- **`delete-vpc-policy-group-prod.py`**: Exclusão de Access Port Bundle Group (VPC).

---

## 2. Modelo REST API (API Inspector)

Endpoint: `POST https://<APIC>/api/node/mo/uni/infra/funcprof/accbundle-<NOME>.json`

Payload de exemplo (baseado no API Inspector):

```json
{
  "infraAccBndlGrp": {
    "attributes": {
      "dn": "uni/infra/funcprof/accbundle-VPC-TESTE-PYTHON",
      "lagT": "node",
      "name": "VPC-TESTE-PYTHON",
      "rn": "accbundle-VPC-TESTE-PYTHON",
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
      },
      {
        "infraRsLacpPol": {
          "attributes": {
            "tnLacpLagPolName": "LACP-ACTIVE",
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

### A. Criação de Access Port Bundle Group (VPC)

#### Via CLI (apenas nome):
```bash
python3 "Policy groups/create-vpc-policy-group-prod.py" --pg-name VPC-TESTE-PYTHON
```

#### Via CLI (completo):
```bash
python3 "Policy groups/create-vpc-policy-group-prod.py" \
  --pg-name VPC-TESTE-PYTHON \
  --aep-name INFRAGOV-DVS-2_VDC-VXLAN-AEP \
  --mcp-if-pol MCP_ENABLE \
  --cdp-if-pol CDP_ENABLE \
  --h-if-pol 10GB \
  --lldp-if-pol LLDP_ENABLE \
  --lacp-pol LACP-ACTIVE
```

#### Via CSV (`Policy groups/vpc_policygroup_input.txt`):
```csv
PG_NAME,AEP_NAME,MCP_IF_POL,CDP_IF_POL,H_IF_POL,LLDP_IF_POL,LACP_POL
VPC-TESTE-PYTHON,INFRAGOV-DVS-2_VDC-VXLAN-AEP,MCP_ENABLE,CDP_ENABLE,10GB,LLDP_ENABLE,LACP-ACTIVE
```

```bash
python3 "Policy groups/create-vpc-policy-group-prod.py" --arquivo "Policy groups/vpc_policygroup_input.txt"
```

---

### B. Deleção de Access Port Bundle Group (VPC)

#### Via CLI:
```bash
python3 "Policy groups/delete-vpc-policy-group-prod.py" --pg-name VPC-TESTE-PYTHON
```

#### Via CSV (`Policy groups/vpc_policygroup_delete.txt`):
```csv
PG_NAME
VPC-TESTE-PYTHON
```

```bash
python3 "Policy groups/delete-vpc-policy-group-prod.py" --arquivo "Policy groups/vpc_policygroup_delete.txt"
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
| `--pg-name` | Nome do Access Port Bundle Group | Sim |
| `--aep-name` | Nome do AEP para associar (infraRsAttEntP) | Não |
| `--mcp-if-pol` | Nome da MCP Interface Policy (infraRsMcpIfPol) | Não |
| `--cdp-if-pol` | Nome da CDP Interface Policy (infraRsCdpIfPol) | Não |
| `--h-if-pol` | Nome da Fabric H Interface Policy (infraRsHIfPol) | Não |
| `--lldp-if-pol` | Nome da LLDP Interface Policy (infraRsLldpIfPol) | Não |
| `--lacp-pol` | Nome da LACP Lag Policy (infraRsLacpPol) | Não |
| `--apic` | IP do APIC (padrão: 172.30.104.5) | Não |
| `--user` | Usuário do APIC | Não |
| `--pass` | Senha do APIC | Não |
