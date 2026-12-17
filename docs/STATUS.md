# Status do projeto — 16/12/2026

## Estado do código

- Firmware: `app_main` desliga as saídas antes da inicialização. RF-01 em andamento: ADC1_CH6 com 16 amostras, conversão `adc_cali` line fitting, calibração de dois pontos carregada da NVS e qualidade de amostra; atualização da calibração depende do bloco Modbus (RF-11).
- Integração: RI-08 em implementação com modelo de registradores, cenários e testes; servidor ainda precisa ser executado/validado. SCADA e gateway continuam como bases iniciais.
- O colega confirmou execução da branch anterior no ESP32; a nova alteração de RF-01 ainda não foi compilada nem testada no dispositivo.
- O núcleo físico e os ensaios F/I/A ainda exigem bancada, sensores, ESP32 e notebook.

| Frente | Situação | Próximo passo |
|---|---|---|
| Etapa III (matriz + arquitetura) | PDF pronto em `entregas/etapa_iii/` | Revisão dos três → **envio no Moodle (atrasada; vencia em 12/11)** |
| Etapa IV (plano de negócios, BMC, Lean Canvas) | PDF pronto em `entregas/etapa_iv/` | Revisão dos três → envio |
| Etapas I e II | Envio não comprovado | Conferir comprovantes no Moodle |
| Requisitos e contratos | v1 publicados (`docs/requisitos`, `docs/arquitetura`) | Leitura e aceite por Vitor e Marcos |
| Firmware | RF-01 em implementação; build desta alteração pendente | Validar RF-01 no ESP32 e seguir RF-02..15 |
| Hardware | Pinagem v1 e Wokwi prontos; montagem real pendente | Compras (`LISTA_MATERIAIS.md`) + checklist PINAGEM §5 |
| SCADA / OPC UA / MQTT | Contratos prontos; nada implementado | Simulador (RI-08) → SCADA (RI-01) |
| IA | Requisitos e métricas definidos | Depende do histórico (RI-07) |

## Decisões pendentes (Pedro / professor)

1. Datas dos marcos M2–M4 e da banca (calendário oficial).
2. Confirmar com o professor se OPC UA via gateway + Elipse E3 demo atende "protocolo OPC", e se LoRa pode ficar como expansão (RX-01).
3. Confirmar a distribuição de papéis com Vitor e Marcos e os usuários do GitHub de cada um, para atribuir as issues.

## Riscos ativos

- Bomba ainda alimentada pela fonte de 19 V na bancada antiga: **não usar** até montar o buck de 9 V (ADR 0005).
- Caminho com acentos quebra o build do ESP-IDF: clonar em `~/sccp`.
