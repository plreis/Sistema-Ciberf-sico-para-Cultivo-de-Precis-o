# Gateway SCCP

Os arquivos desta pasta são a implementação empacotável do RI-04 a RI-07.

## Iniciar

1. Gere o arquivo de usuários em um host com Mosquitto instalado:

```bash
mosquitto_passwd -c passwd gateway
mosquitto_passwd passwd dashboard
mosquitto_passwd passwd ia
mosquitto_passwd passwd operador
```

2. Mantenha `passwd` fora do Git.
3. Inicie os serviços:

```bash
docker compose -f integracao/scada/docker-compose.yml up -d
docker compose -f integracao/gateway/docker-compose.yml up -d
```

O gateway usa a rede Docker externa `sccp_internal`, criada pelo stack do
SCADA. Inicie o SCADA antes do gateway. O host Modbus configurado no fluxo é
`modbus-simulator`.

## Serviços

- MQTT: porta `1883`, somente LAN, usuários definidos por ACL.
- Node-RED: `http://localhost:1880`.
- OPC UA: `opc.tcp://localhost:4840/sccp`.
- Dashboard: configure o nó HTTP/Dashboard no Node-RED com acesso local.

Para usar um ESP32 físico, altere `tcpHost` no fluxo para o endereço IP da LAN
e mantenha o gateway na mesma rede alcançável. Configure as credenciais dentro
do próprio Node-RED; não as versione.

O tradutor MQTT puro `telemetry.py` converte um snapshot de 42 registradores IR
no payload versionado e é coberto por testes contra `telemetria.schema.json`.
Ele ainda não é publicado automaticamente pelo fluxo Node-RED; essa integração
ponta a ponta permanece pendente.
