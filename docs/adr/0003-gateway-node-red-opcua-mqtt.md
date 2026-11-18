# ADR 0003 — Gateway Node-RED para OPC UA e MQTT

Status: aceita (18/11/2026), Etapa III, parâmetros P16–P18 da matriz morfológica.

**Contexto.** A disciplina pede SCADA, redes industriais, OPC e IIoT. Implementar OPC UA e MQTT no próprio ESP32 aumentaria memória, tempo de projeto e superfície de falha no controlador que guarda as proteções.

**Decisão.** O ESP32 fala só Modbus TCP. Um gateway Node-RED no notebook lê o Modbus e publica um servidor OPC UA (porta 4840) e mensagens MQTT (Mosquitto), preservando qualidade e tempo (ver INTEGRACAO_OPCUA_MQTT.md).

**Consequências.** + firmware simples e testável; + integrações trocáveis sem regravar o ESP32; + desenvolvimento paralelo com simulador. − o notebook vira ponto único para OPC UA/MQTT (o controle local não depende dele); − mais uma peça para versionar (fluxos exportados no repositório). Contingência: serviço Python (pymodbus + asyncua + paho) com os mesmos contratos.
