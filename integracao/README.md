# Integração industrial — área do Marcos

Requisitos: [REQUISITOS §3](../docs/requisitos/REQUISITOS.md#3-integração-industrial--responsável-marcos) (RI-01..RI-09). Contratos: [CONTRATO_MODBUS](../docs/arquitetura/CONTRATO_MODBUS.md), [mapa_modbus_v1.csv](../docs/arquitetura/mapa_modbus_v1.csv), [INTEGRACAO_OPCUA_MQTT](../docs/arquitetura/INTEGRACAO_OPCUA_MQTT.md), [telemetria.schema.json](../docs/arquitetura/telemetria.schema.json).

| Pasta | Conteúdo esperado | Requisito |
|---|---|---|
| `simulador/` | Servidor Modbus TCP em Python (pymodbus) que implementa o mapa v1, com cenários. **Comece por aqui:** destrava o SCADA sem hardware. | RI-08 |
| `scada/` | `docker-compose.yml` do SCADA-LTS com versão fixada + configuração exportada (JSON) | RI-01..03 |
| `gateway/` | `flows.json` e `package.json` do Node-RED (Modbus → OPC UA, MQTT, SQLite, dashboard) + `mosquitto.conf`/ACL de exemplo, sem senhas | RI-04..07 |
| `testes/` | Testes de contrato (cliente pymodbus contra simulador/ESP32), validação do JSON Schema e roteiros I01..I09 | I01..I09 |

Ordem sugerida: simulador → SCADA lendo o simulador (Conceito B, marco M2) → gateway OPC UA → MQTT + dashboard + histórico (M3).

## Estado atual resumido

- Implementado/testado localmente: simulador e cenários, mapa SCADA, bridge
  MQTT, servidor OPC UA Python, histórico SQLite/CSV e dashboard HTTP/SSE.
- SCADA: visão básica/alarmes existentes no ambiente local; telas detalhadas,
  alarmes individuais por bits e evidências completas permanecem pendentes.
- Gateway: Mosquitto autenticado e ACL; Node-RED usa imagem própria Node.js 22
  com os pacotes Dashboard 2.0, Modbus, OPC UA e SQLite instalados. O fluxo
  visual/exportado Dashboard 2.0 ainda não está concluído.
- OPC UA: servidor próprio testado com cliente Python; cliente industrial
  externo e RI-09 continuam pendentes.
- Aceite físico/final: ESP32, 24 h de histórico, celular/dashboard e
  demonstrações industriais ainda exigem bancada ou sessão externa.

## RI-08 — simulador Modbus

Instale as dependências no ambiente Python 3.11+ do projeto:

```bash
python -m pip install -r integracao/requirements.txt
python -m integracao.simulador.simulador --scenario normal
```

O servidor escuta por padrão em `127.0.0.1:502`, Unit ID `1`. Para acesso do
SCADA em outra máquina ou container, informe explicitamente uma interface da
LAN, por exemplo `--host 0.0.0.0`, e mantenha a porta restrita à rede local.

Cenários disponíveis: `normal`, `solo-secando`, `nivel-baixo`, `sensor-falho`,
`timeout-bomba`, `relogio-invalido`, `luz-nao-confirmada`,
`temperatura-alta` e `temperatura-baixa`.
O mapa é validado contra `docs/arquitetura/mapa_modbus_v1.csv` antes de iniciar.
Os testes do modelo rodam sem ESP32:

```bash
python -m pytest integracao/testes
```
