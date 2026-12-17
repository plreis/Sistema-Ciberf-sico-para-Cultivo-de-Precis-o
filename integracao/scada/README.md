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

## Cobertura atual de alarmes (RI-03)

O JSON versionado inclui os seguintes detectores de pontos:

| Condição | Fonte | Detector atual |
|---|---|---|
| Qualquer alarme do controlador | `alarms` | valor acima de `0` |
| Qualidade do solo inválida | `soil_q` | valor acima de `1` |
| Nível baixo | `level` | valor acima de `1` (`2 = BAIXO`) |
| Relógio inválido | `clock_valid` | valor abaixo de `1` |
| Luz não confirmada/qualidade inválida | `light_q` | valor acima de `1` |
| Timeout da bomba, temperatura e outros bits | `alarms` | cobertura geral pelo campo de bits; não há separação individual apenas por detectores simples de limite |
| Perda de comunicação (>5 s) | fonte Modbus IP | alarmes da fonte configurados no `dataSources`; ajustar o nível/prazo de comunicação no SCADA e validar a resposta |

Os bits individuais de `alarms` devem ser separados por lógica ou scripting
composto no SCADA para distinguir timeout da bomba, luz não confirmada,
temperatura alta/baixa e outros eventos. Os nomes de alarmes individuais não
devem ser considerados concluídos apenas pela detecção geral do registrador
`alarms`. Os cenários `nivel-baixo` e `sensor-falho` podem ser usados para
validação local; os demais cenários precisam ser implementados no simulador ou
provocados na bancada.

## Telas previstas (RI-02)

O repositório não contém ainda uma exportação de visuais gráficos do SCADA.
Para o aceite visual, montar no SCADA e registrar evidências de:

- **Sinótico:** estados, valores e qualidade de solo, ar, substrato, nível,
  saídas e comunicação.
- **Tendências:** solo, temperatura, umidade relativa, VPD e saídas.
- **Alarmes e eventos:** histórico, reconhecimento e estado ativo.
- **Parâmetros:** confirmação antes de escrita e escrita por bloco completo.
- **Diagnóstico:** idade das amostras, boot ID, comunicação e último comando.

Qualidade ruim deve ser destacada e não apresentada como valor normal.

O roteiro detalhado de tendências, diagnóstico, parâmetros e evidências está em
[docs/evidencias/RI02_SCADA.md](../../docs/evidencias/RI02_SCADA.md). A escrita
de parâmetros não deve ser feita ponto a ponto nos HR write-only; o SCADA/gateway
precisa montar e confirmar o bloco completo conforme o contrato.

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

Valores aceitos: `normal`, `solo-secando`, `nivel-baixo`, `sensor-falho`,
`timeout-bomba`, `relogio-invalido`, `luz-nao-confirmada`,
`temperatura-alta` e `temperatura-baixa`.
Para voltar ao cenário padrão, remova a variável do ambiente antes de subir o
Compose novamente.

Os dados do banco persistem no volume `scada_db_data`. Exportações da
configuração devem ser colocadas nesta pasta como `sccp-v1.json`.
