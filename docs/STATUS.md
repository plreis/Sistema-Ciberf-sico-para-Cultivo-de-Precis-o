# Status do projeto — 17/12/2026

## Estado do código

- Firmware: `app_main` desliga as saídas antes da inicialização. O núcleo puro de configuração/calibração/VPD está no repositório e há testes unitários iniciais; partes do firmware ainda dependem de validação no ESP32.
- Integração: o simulador Modbus v1, os cenários e os testes de contrato estão no repositório. A configuração do SCADA-LTS foi importada e validada com o simulador; o gateway continua como base inicial.
- A PR #24 foi concluída e incorporada à `main` no commit `cd00b17`.
- O núcleo físico e os ensaios F/I/A ainda exigem bancada, sensores, ESP32 e notebook.

| Frente | Situação | Próximo passo |
|---|---|---|
| Etapa III (matriz + arquitetura) | PDF pronto em `entregas/etapa_iii/` | Revisão dos três → **envio no Moodle (atrasada; vencia em 12/11)** |
| Etapa IV (plano de negócios, BMC, Lean Canvas) | PDF pronto em `entregas/etapa_iv/` | Revisão dos três → envio |
| Etapas I e II | Envio não comprovado | Conferir comprovantes no Moodle |
| Requisitos e contratos | v1 publicados (`docs/requisitos`, `docs/arquitetura`) | Leitura e aceite por Vitor e Marcos |
| Firmware | Núcleo puro e testes iniciais presentes; RF-01 parcial no código e saída segura no reset. RF-02..15 têm estado detalhado em `firmware/README.md`. | ESP-IDF/compilador não disponíveis nesta sessão; validar a versão atual no ESP32 e seguir RF-02..15 |
| Hardware | Pinagem v1 e Wokwi prontos; montagem real pendente | Compras (`LISTA_MATERIAIS.md`) + checklist PINAGEM §5 |
| Simulador / SCADA | Simulador v1 e cenários implementados; mapa de 73 pontos versionado e importado no SCADA, com 62 pontos habilitados e 11 HR somente de escrita desabilitados | Completar telas e alarmes (RI-02/RI-03) e repetir o aceite com ESP32 ou ambiente limpo |
| OPC UA / MQTT / dashboard / histórico | MQTT/OPC UA e histórico têm implementações iniciais; dashboard não concluído | Validar ponta a ponta, executar I08 e concluir RI-06/RI-09 |
| IA | Requisitos e métricas definidos | Depende do histórico (RI-07) |

## Integração industrial

| Requisito | Estado atual | Falta para aceite |
|---|---|---|
| **RI-01 — SCADA e mapa Modbus** | Parcial: SCADA-LTS em Docker, mapa v1 importado e leituras verificadas com o simulador. | Ambiente limpo/reprodutível e validação do mesmo procedimento com ESP32; fixar digests das imagens, se o aceite exigir. |
| **RI-02 — Telas do SCADA** | Visão básica criada no ambiente local; roteiro detalhado de tendências, diagnóstico e parâmetros versionado em `docs/evidencias/RI02_SCADA.md`. | Sinótico completo, capturas/tendências, alarmes/eventos, parâmetros seguros por bloco e revisão visual. |
| **RI-03 — Alarmes** | Timeout da bomba, relógio, luz e temperaturas alta/baixa validados no simulador/SCADA; perda de comunicação registrada e simulador restaurado. Evidência em `docs/evidencias/RI03_SCADA.md`. | Configurar alarmes individuais por bits, reconhecer os eventos e registrar evidências completas de nível baixo/sensor falho/perda de comunicação. |
| **RI-04 — OPC UA** | Pendente; gateway é uma base inicial. | Polling Modbus a 1 s, servidor OPC UA, qualidade/`SourceTimestamp`, método de comando e autenticação. |
| **RI-05 — MQTT** | Pendente; arquivos de Mosquitto/ACL presentes, publicação ponta a ponta não concluída. | Telemetria a 5 s, estado retained, alarmes por evento, validação pelo JSON Schema e rejeição de cliente anônimo. |
| **RI-06 — Dashboard** | Implementação inicial somente leitura em HTTP/SSE (`:1889`) com indicadores, alarmes e gráfico local do solo; não usa Dashboard 2.0 do Node-RED. | Integrar ao Node-RED Dashboard 2.0 ou obter aceite do dashboard equivalente, validar 24 h e atualização em até 5 s pelo celular. |
| **RI-07 — Histórico** | Implementação inicial: serviço assina MQTT, grava SQLite e exporta CSV; persistência validada por execução curta. | Executar o ensaio de 24 h e comprovar ausência de lacunas maiores que 15 s, exceto falhas registradas. |
| **RI-08 — Simulador** | Implementado e testado no repositório, com cenários `normal`, `solo-secando`, `nivel-baixo` e `sensor-falho`. | Demonstrar equivalência com o ESP32 físico, trocando apenas o IP/dispositivo. |
| **RI-09 — Segundo cliente OPC UA** | Servidor próprio implementado e testado com cliente Python asyncua; roteiros/evidências preparados em `docs/evidencias/RI09_OPC_UA.md`. | Evidência com Elipse E3 Demo ou outro cliente OPC UA industrial externo. |

## Decisões pendentes (Pedro / professor)

1. Datas dos marcos M2–M4 e da banca (calendário oficial).
2. Confirmar com o professor se OPC UA via gateway + Elipse E3 demo atende "protocolo OPC", e se LoRa pode ficar como expansão (RX-01).
3. Confirmar a distribuição de papéis com Vitor e Marcos e os usuários do GitHub de cada um, para atribuir as issues.

## Riscos ativos

- Bomba alimentada pela fonte de 19 V na bancada antiga: **não usar** até montar o buck de 9 V (ADR 0005).
- Caminho com acentos quebra o build do ESP-IDF: clonar em `~/sccp`.
