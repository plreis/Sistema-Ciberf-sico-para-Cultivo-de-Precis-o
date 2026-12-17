# SCADA-LTS

## Iniciar

```bash
docker compose -f integracao/scada/docker-compose.yml up -d --build
```

Acesse `http://localhost:8080/Scada-LTS`.
No primeiro acesso da imagem v2.7.8, entre com `admin` / `admin` e troque a
senha antes de usar o SCADA fora deste ambiente local.

O Compose inicia também o simulador Modbus na rede interna. Configure no SCADA
uma fonte `Modbus/IP` com:

- transporte `TCP`;
- host `modbus-simulator`, porta `502`, Unit ID `1`;
- polling de `1 s`, timeout de `1 s`;
- offsets baseados em zero e tipo `Input Register` para os pontos `IR`.

Para cadastrar o mapa completo, importe `integracao/scada/sccp-v1.json` na
tela **System settings > Import/Export**, usando a área de importação JSON.
O arquivo preserva as 73 entradas do mapa v1: 42 registradores `IR` e 31
registradores `HR`, com offsets zero-based, tipos, escalas, unidades e
descrições conforme `docs/arquitetura/mapa_modbus_v1.csv`. Ficam habilitados
apenas os 62 pontos legíveis (42 `IR` e 20 `HR`); os 11 registradores HR
somente de escrita ficam desabilitados, pois o contrato não permite lê-los
via FC03. A fonte agrupa leituras contíguas; a leitura de `IR` offset `0`,
quantidade `42`, foi validada no SCADA e `map_version` retornou `100`.

O ponto `alarms` gera evento urgente quando qualquer bit de alarme está ativo;
`soil_q` gera evento urgente para códigos de qualidade acima de `1`. Todos os
pontos permanecem não graváveis pelo SCADA. As gravações do protocolo exigem
blocos completos via FC16; não habilite escrita individual antes de
implementar uma integração que preserve essa atomicidade.

O simulador não publica a porta `502` no host: ele fica acessível apenas aos
serviços do mesmo Compose. O MySQL do SCADA também fica restrito à rede interna
e persiste seus dados no volume `scada_db_data`. A senha root `root` configurada
no Compose é apenas para desenvolvimento local; não reutilize essa configuração
em rede compartilhada ou produção. A interface web é publicada somente em
`localhost:8080`.

Para trocar o cenário, defina
`SCCP_SIMULATOR_SCENARIO` antes de iniciar:

```powershell
$env:SCCP_SIMULATOR_SCENARIO = "nivel-baixo"
docker compose -f integracao/scada/docker-compose.yml up -d --build
```

Valores aceitos: `normal`, `solo-secando`, `nivel-baixo` e `sensor-falho`.
Para voltar ao cenário padrão, remova a variável do ambiente antes de subir o
Compose novamente.

Os dados do banco persistem no volume `scada_db_data`. Exportações da
configuração devem ser colocadas nesta pasta como `sccp-v1.json`.
