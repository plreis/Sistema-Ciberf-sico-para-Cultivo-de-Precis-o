# SCADA-LTS

## Iniciar

```bash
docker compose -f integracao/scada/docker-compose.yml up -d --build
```

Acesse `http://localhost:8080/Scada-LTS`.

O Compose inicia também o simulador Modbus na rede interna. Configure no SCADA
uma fonte `Modbus/IP` com:

- transporte `TCP`;
- host `modbus-simulator`, porta `502`, Unit ID `1`;
- polling de `1 s`, timeout de `1 s`;
- offsets baseados em zero e tipo `Input Register` para os pontos `IR`.

Para validar a conexão, crie o ponto `map_version` como registrador de entrada
no offset `0`, tipo inteiro sem sinal de 16 bits, multiplicador `1` e aditivo
`0`. O valor esperado é `100`. O mapa completo, tipos e escalas estão em
`docs/arquitetura/mapa_modbus_v1.csv`.

O simulador não publica a porta `502` no host: ele fica acessível apenas aos
serviços do mesmo Compose. Para trocar o cenário, defina
`SCCP_SIMULATOR_SCENARIO` antes de iniciar:

```powershell
$env:SCCP_SIMULATOR_SCENARIO = "nivel-baixo"
docker compose -f integracao/scada/docker-compose.yml up -d --build
```

Valores aceitos: `normal`, `solo-secando`, `nivel-baixo` e `sensor-falho`.
Para voltar ao cenário padrão, remova a variável do ambiente antes de subir o
Compose novamente.

Os dados persistem no volume `scada_data`. Exportações da configuração devem ser
colocadas nesta pasta como `sccp-v1.json`.
