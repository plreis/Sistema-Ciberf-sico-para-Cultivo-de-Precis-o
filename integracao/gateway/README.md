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
docker compose up -d
```

## Serviços

- MQTT: porta `1883`, somente LAN, usuários definidos por ACL.
- Node-RED: `http://localhost:1880`.
- OPC UA: `opc.tcp://localhost:4840/sccp`.
- Dashboard: configure o nó HTTP/Dashboard no Node-RED com acesso local.

Antes do aceite, substitua `tcpHost: 127.0.0.1` no fluxo pelo IP do ESP32 ou
simulador e configure as credenciais dentro do próprio Node-RED.
