# SCADA-LTS

## Iniciar

```bash
docker compose up -d
```

Acesse `http://localhost:8080/Scada-LTS`.

Configure uma fonte Modbus/IP com Unit ID `1`, polling `1 s`, IP do simulador ou
ESP32 e offsets baseados em zero definidos no contrato.

Os dados persistem no volume `scada_data`. Exportações da configuração devem ser
colocadas nesta pasta como `sccp-v1.json`.
