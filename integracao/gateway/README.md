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

2. Defina senhas temporárias/locais em variáveis de ambiente; não as coloque
   no Compose nem no Git:

```bash
$env:SCCP_MQTT_GATEWAY_PASSWORD = "<senha gateway>"
$env:SCCP_MQTT_DASHBOARD_PASSWORD = "<senha dashboard>"
$env:SCCP_MQTT_IA_PASSWORD = "<senha ia>"
$env:SCCP_MQTT_OPERADOR_PASSWORD = "<senha operador>"
```

3. Inicie os serviços:

```bash
docker compose -f integracao/scada/docker-compose.yml up -d
docker compose -f integracao/gateway/docker-compose.yml up -d --build
```

O gateway usa a rede Docker externa `sccp_internal`, criada pelo stack do
SCADA. Inicie o SCADA antes do gateway. O host Modbus configurado no fluxo é
`modbus-simulator`.

## Serviços

- MQTT: porta `1883`, somente LAN, usuários definidos por ACL.
- Node-RED: `http://localhost:1880`; imagem própria Node.js 22 com pacotes
  Dashboard 2.0, Modbus, OPC UA e SQLite instalados.
- OPC UA: `opc.tcp://localhost:4840/sccp`.
- Dashboard próprio de referência: `http://localhost:1889`.

## OPC UA

O serviço `opcua` expõe `opc.tcp://localhost:4840/sccp`, lê o Modbus a cada
1 s e publica um subconjunto inicial do endereço descrito no contrato. O método
`SCCP/Metodos/SolicitarIrrigacao(duracao_s)` monta o bloco de comando 32–38.

A autenticação de usuário está ativada para `operador`; a fase atual usa
UsernameToken sem criptografia de transporte e o projeto ainda não atingiu
Sign & Encrypt (expansão RX/segurança posterior). Acesso anônimo é recusado.

Defina `SCCP_OPC_OPERATOR_PASSWORD` junto com as senhas MQTT antes de iniciar:

```powershell
$env:SCCP_OPC_OPERATOR_PASSWORD = "<senha OPC UA>"
docker compose -f integracao/gateway/docker-compose.yml up -d --build opcua
```

Esta implementação não substitui a configuração/validação de um cliente
industrial completo nem demonstra RI-09.

Para usar um ESP32 físico, altere `tcpHost` no fluxo para o endereço IP da LAN
e mantenha o gateway na mesma rede alcançável. Configure as credenciais dentro
do próprio Node-RED; não as versione.

O tradutor MQTT puro `telemetry.py` converte um snapshot de 42 registradores IR
no payload versionado e é coberto por testes contra `telemetria.schema.json`.
O serviço `bridge` lê o simulador/ESP32 a cada 1 s e publica telemetria a cada
5 s, estado retained e eventos de alarme no Mosquitto autenticado. A integração
com Node-RED/OPC UA permanece separada e não deve ser considerada concluída.

Exemplo de assinatura com usuário autorizado:

```bash
docker exec gateway-mosquitto-1 mosquitto_sub -h localhost \
  -t 'sccp/v1/utfpr/zona01/#' -u dashboard -P "<senha dashboard>" -v
```

## Dashboard

O serviço `dashboard` é uma interface somente leitura em `http://localhost:1889`,
assina telemetria MQTT autenticada e atualiza indicadores e alarmes via
Server-Sent Events. Ele também mantém uma janela local de até 24 h para o
gráfico do solo.

Esta implementação atende a uma demonstração funcional do dashboard, mas não
usa os nós Dashboard 2.0 do Node-RED; RI-06 ainda exige integração/validação
formal do dashboard solicitado no repositório.

A imagem Node-RED foi atualizada para Node.js 22 e inclui os pacotes
`@flowfuse/node-red-dashboard`, `node-red-contrib-modbus`,
`node-red-contrib-opcua` e `node-red-node-sqlite`. Os fluxos visuais Dashboard
2.0 ainda não estão montados/exportados; o dashboard HTTP/SSE acima é uma
implementação inicial separada.

## Histórico

O serviço `history` assina a telemetria MQTT com o usuário autenticado `gateway`,
grava os registros em `/data/sccp_history.sqlite` e atualiza
`/data/sccp_history.csv` a cada 60 s. Os arquivos ficam no volume Docker
`gateway_data`.

O critério I08 de 24 h (sem lacuna maior que 15 s) é um ensaio operacional:
deve ser executado com o stack ligado por 24 h e os logs devem registrar
interrupções simuladas/observadas. Uma execução curta valida a persistência,
mas não substitui o ensaio prolongado.
