# MANUAL DE AUTOMAÇÃO DE PORTAS TRUNK (H) NO CISCO ACI

Este manual documenta os scripts Python desenvolvidos para automatizar o ciclo de vida de **portas trunk (infraHPortS)** dentro de Access Port Profiles no Cisco ACI. Permite criação de portas com bloco de portas (`infraPortBlk`) e associação a Access Port Group (`infraRsAccBaseGrp`), além da exclusão, suportando execução via linha de comando (CLI) ou arquivos de configuração (CSV/TXT).

---

## 1. Estrutura de Scripts na Pasta `profile`

- **`create-trunk-port-prod.py`**: Cria uma porta trunk (H) dentro de um Access Port Profile, com bloco de portas e associação opcional a Access Port Group.
- **`delete-trunk-port-prod.py`**: Exclui uma porta trunk do Access Port Profile.

---

## 2. Modelo REST API (API Inspector)

Endpoint: `POST https://<APIC>/api/node/mo/uni/infra/accportprof-<PROFILE>/hports-<PORTA>-typ-range.json`

Payload de exemplo (baseado no API Inspector):

```json
{
  "infraHPortS": {
    "attributes": {
      "dn": "uni/infra/accportprof-LEAF225-IntP/hports-Port13-typ-range",
      "name": "Port13",
      "rn": "hports-Port13-typ-range",
      "status": "created,modified"
    },
    "children": [
      {
        "infraPortBlk": {
          "attributes": {
            "dn": "uni/infra/accportprof-LEAF225-IntP/hports-Port13-typ-range/portblk-block2",
            "fromPort": "13",
            "toPort": "13",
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
            "tDn": "uni/infra/funcprof/accportgrp-BR1DH1GB23RVVDCP13-DVS3-ONBOARD3",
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

### A. Criação de Porta Trunk (H)

#### Via CLI (mínimo):
```bash
python3 "profile/create-trunk-port-prod.py" \
  --acc-port-prof LEAF225-IntP \
  --h-port-name Port13 \
  --from-port 13 \
  --to-port 13
```

#### Via CLI (completo):
```bash
python3 "profile/create-trunk-port-prod.py" \
  --acc-port-prof LEAF225-IntP \
  --h-port-name Port13 \
  --from-port 13 \
  --to-port 13 \
  --port-block-name block2 \
  --acc-base-grp uni/infra/funcprof/accportgrp-BR1DH1GB23RVVDCP13-DVS3-ONBOARD3
```

#### Via CSV (`profile/trunk_input.txt`):
```csv
ACC_PORT_PROF,H_PORT_NAME,FROM_PORT,TO_PORT,PORT_BLOCK_NAME,ACC_BASE_GRP
LEAF225-IntP,Port13,13,13,block2,uni/infra/funcprof/accportgrp-BR1DH1GB23RVVDCP13-DVS3-ONBOARD3
```

```bash
python3 "profile/create-trunk-port-prod.py" --arquivo "profile/trunk_input.txt"
```

---

### B. Deleção de Porta Trunk (H)

#### Via CLI:
```bash
python3 "profile/delete-trunk-port-prod.py" \
  --acc-port-prof LEAF225-IntP \
  --h-port-name Port13
```

#### Via CSV (`profile/trunk_delete.txt`):
```csv
ACC_PORT_PROF,H_PORT_NAME
LEAF225-IntP,Port13
```

```bash
python3 "profile/delete-trunk-port-prod.py" --arquivo "profile/trunk_delete.txt"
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
| `--h-port-name` | Nome da porta trunk (ex: Port13) | Sim |
| `--from-port` | Porta inicial do bloco | Sim |
| `--to-port` | Porta final do bloco | Sim |
| `--port-block-name` | Nome do bloco de portas (padrão: block1) | Não |
| `--acc-base-grp` | DN do Access Port Group para associar (infraRsAccBaseGrp) | Não |
| `--apic` | IP do APIC (padrão: 172.30.104.5) | Não |
| `--user` | Usuário do APIC | Não |
| `--pass` | Senha do APIC | Não |
