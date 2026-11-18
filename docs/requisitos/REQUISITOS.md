# Requisitos do SCCP — baseline v1

**Projeto:** Sistema Ciberfísico para Cultivo de Precisão (SCCP) · produto-piloto *SCCP Box*  
**Disciplina:** Oficina de Integração 2 — UTFPR — Prof. Wagner Endo  
**Arquiteto/integrador:** Pedro · **Firmware:** Vitor · **Integração industrial:** Marcos  
**Versão:** v1 — 18/11/2026

Este é o documento que define **o que** cada um precisa implementar e **como o trabalho será aceito**. O **como fazer** fica a critério de quem implementa, desde que os contratos sejam respeitados:

- [`docs/arquitetura/CONTRATO_MODBUS.md`](../arquitetura/CONTRATO_MODBUS.md): registradores do ESP32.
- [`docs/arquitetura/INTEGRACAO_OPCUA_MQTT.md`](../arquitetura/INTEGRACAO_OPCUA_MQTT.md): OPC UA, MQTT e mapeamento de qualidade.
- [`docs/hardware/PINAGEM.md`](../hardware/PINAGEM.md): GPIOs e circuitos de potência.

Cada requisito vira uma ou mais *issues* no GitHub. Mudar um requisito ou um contrato exige PR revisado pelo arquiteto.

**Palavras normativas:** **DEVE** é obrigatório para aceite. **DEVERIA** é desejável e pode virar dívida técnica registrada. **PODE** é opcional.

---

## 1. Escopo do protótipo

Uma caixa de cultivo de 40 × 40 × 60 cm com **um tomateiro Micro-Tom** (cultivar anã usada em pesquisa). O ESP32 controla irrigação, exaustão e iluminação **localmente**. O notebook concentra a supervisão (SCADA-LTS), a interoperabilidade (OPC UA), a mensageria IIoT (MQTT) e a IA consultiva.

**Fora do escopo do protótipo:** tensão de rede (127/220 V) manipulada pela equipe, nuvem pública, CO₂, múltiplas zonas físicas e LoRaWAN público. LoRa ponto a ponto fica como expansão da fase 3 (RX-01).

---

## 2. Firmware do ESP32 — responsável: Vitor

| ID | Requisito | Critério de aceite | Testes |
|---|---|---|---|
| **RF-01** | Aquisição do substrato: o firmware DEVE ler a sonda capacitiva (GPIO34, ADC1_CH6) com sobreamostragem ≥ 16, converter para mV com `adc_cali` (*line fitting*) e calcular o índice 0–1000 (‰) por calibração de 2 pontos (seco/saturado) armazenada em NVS. Período de 1 s. | Índice e mV publicados. Sem calibração válida, a qualidade é `SEM_CALIBRACAO` e a irrigação automática fica bloqueada. Falha de leitura vira `ERRO` (nunca valor zero na média). | U01, U02 |
| **RF-02** | Temperatura do substrato com DS18B20 (GPIO4, 1-Wire, pull-up de 4,7 kΩ). DEVE verificar CRC. Período de 2 s. | Desconectar o sensor gera `ERRO` em até 2 ciclos e alarme bit 2. Ao reconectar, o valor volta a `VALIDA` sem reset. | U02, F02 |
| **RF-03** | Clima do ar com DHT22 (GPIO16), período ≥ 2 s, *checksum* verificado. DEVE calcular o VPD (equação de Tetens) com qualidade derivada: VPD só é válido se temperatura e UR forem válidas. | VPD conferido contra 3 casos de referência na tabela de U09 (erro ≤ 0,01 kPa). | U09 |
| **RF-04** | Confirmação de luz por LDR (GPIO35). Se a luz estiver comandada ligada e a leitura ficar abaixo do limiar por > 30 s, DEVE gerar o alarme `LUZ_NAO_CONFIRMADA`. | Com o LED desconectado e a luz comandada, o alarme aparece em ≤ 35 s. | F03 |
| **RF-05** | Nível do reservatório por boia (GPIO14, pull-up interno). Contato fechado = água OK. Debounce de 500 ms. **Circuito aberto DEVE significar nível baixo** (*fail-safe*). | Cortar o fio da boia bloqueia a bomba em ≤ 1 s, inclusive no modo manual. | U05, F01 |
| **RF-06** | Irrigação automática por pulsos com a máquina IDLE → DOSING → ABSORPTION → IDLE e o estado LOCKOUT (ver ARQUITETURA §estados). Inicia só com índice < limiar seco, solo `VALIDA`, nível OK e cota diária disponível. | Desligamento garantido em `pump_max_on_s`. Nenhum novo pulso durante a absorção. Cota diária (`max_daily_pump_s`) respeitada. Timeout leva a LOCKOUT, que exige ACK. | U03, U04 |
| **RF-07** | Exaustão (relé 1, GPIO27) com histerese de temperatura **ou** de UR. Tempo mínimo ligado/desligado de 60 s. | Uma única comutação por cruzamento de limiar. Limites incoerentes (desliga ≥ liga) são rejeitados na configuração. | U06 |
| **RF-08** | Iluminação: relé 2 (GPIO33) habilita o LED e o PWM no GPIO26 (LEDC, 1 kHz, 10 bits) dimeriza. Fotoperíodo por minuto do dia em hora local (UTC−3 fixo), com rampa de nascer/pôr do sol configurável. Janela que cruza a meia-noite DEVE funcionar. | Sem hora válida (SNTP), a luz automática fica desligada e o alarme `RELOGIO` é ativado. As bordas da janela são testadas, inclusive 23:59 → 00:00. | U07 |
| **RF-09** | Modos por atuador: OFF / MANUAL / AUTO. Comando manual DEVE ter duração finita (≤ limite configurado) e passar pelos mesmos intertravamentos. O potenciômetro (GPIO32) só atua no estado MAINTENANCE. | Comando sem duração, ou com duração acima do teto, é rejeitado com código 3. Comando com nível baixo é rejeitado com código 4. | U05, U08 |
| **RF-10** | Estado global BOOT → SELF_TEST → READY, com FAULT e MAINTENANCE. No boot, todas as saídas ficam desligadas **antes** de qualquer outra inicialização. Comandos de sessões anteriores são descartados. | Ao resetar com a bomba ligada, a saída cai e permanece em 0 até READY + condição válida (verificar com LED/osciloscópio). | U10, F04 |
| **RF-11** | Servidor Modbus TCP (porta 502, Unit ID 1) conforme o CONTRATO_MODBUS v1. *Snapshot* copiado sob mutex. Escrita de configuração por bloco inteiro, validada e atômica. Comandos com sequência e boot ID. | Teste de contrato com `ferramentas/simulador` (cliente pymodbus) passa 100%. Escrita parcial ou inválida não altera nada. | U11, I01 |
| **RF-12** | Wi-Fi STA com reconexão automática e SNTP. Credenciais via `menuconfig`/NVS, **nunca no código**. A perda de rede NÃO DEVE afetar o controle local. | Com o roteador desligado por 5 min, a irrigação e a exaustão continuam. Ao voltar, a reconexão ocorre sem reset. | I02 |
| **RF-13** | IHM local: OLED SSD1306 (I2C 0x3C, GPIO21/22) com telas Resumo, Sensores, Atuadores, Alarmes e Rede. Botão (GPIO13): toque curto = próxima tela; 3 s = reconhecer alarme. Buzzer (GPIO17) em alarme crítico, silenciável. | Todas as telas navegáveis. O ACK local aparece no SCADA como último comando, com origem LOCAL. | F05 |
| **RF-14** | Persistência em NVS da configuração e da calibração com versão e CRC. Dados corrompidos ou ausentes DEVEM resultar em padrões seguros + alarme `CONFIG`. | Apagar a NVS (`idf.py erase-flash`) e reiniciar: o sistema sobe com os padrões, com a bomba bloqueada até a calibração. | U12 |
| **RF-15** | Log serial em CSV (cabeçalho fixo, 1 linha/s) com `boot_id`, `seq`, sensores, qualidade, saídas e alarmes, compatível com `ferramentas/bancada/salvar_serial.py` (atualizar o script se necessário). | Uma captura de 10 min é importada sem erro. | F06 |

**Limites de projeto (padrões de fábrica, todos configuráveis pelo bloco de config):** limiar seco 350 ‰ · alvo úmido 550 ‰ · dose de 8 s · absorção de 20 min · máximo de 30 s por evento · cota de 120 s/dia · exaustor liga a 28,0 °C e desliga a 26,0 °C · exaustor liga com 80 % de UR e desliga com 70 % · luz das 06:00 às 22:00 (16 h) · rampa de 20 min · dimer máximo de 800 ‰ · duty máximo da bomba 1000 ‰ (o limite de tensão é feito no hardware, ver PINAGEM).

> Os limites agronômicos acima são **pontos de partida para o tomateiro** e serão ajustados com os dados da própria caixa. O índice do substrato é relativo à calibração e **não** é teor volumétrico de água.

---

## 3. Integração industrial — responsável: Marcos

| ID | Requisito | Critério de aceite | Testes |
|---|---|---|---|
| **RI-01** | SCADA-LTS em Docker no notebook, com versão/*digest* fixados no `docker-compose.yml` do repositório. Fonte de dados Modbus IP apontando para o ESP32 ou para o simulador. Todos os pontos do mapa v1 com escala, unidade e tipo corretos. | `docker compose up` reproduz o ambiente do zero. A configuração exportada (JSON) é versionada em `integracao/scada/`. | I01 |
| **RI-02** | Telas do SCADA: (a) **Sinótico** da caixa com valores, estados e qualidade; (b) **Tendências** (solo, T, UR, VPD, saídas); (c) **Alarmes e eventos**; (d) **Parâmetros**, com escrita do bloco de configuração e confirmação; (e) **Diagnóstico** (idade das amostras, boot ID, comunicação, último comando). | Revisão visual com o arquiteto. Valor com qualidade ruim aparece destacado e nunca como valor normal. | I03 |
| **RI-03** | Alarmes no SCADA: sensor inválido, nível baixo, timeout da bomba, relógio inválido, luz não confirmada, temperatura fora da faixa e **perda de comunicação (> 5 s sem resposta)**. | Cada alarme é provocado (simulador ou bancada), registrado e reconhecido. | I04 |
| **RI-04** | Gateway Node-RED (versão fixada) lê o Modbus a 1 s e expõe um **servidor OPC UA** (porta 4840) com o espaço de endereços de INTEGRACAO_OPCUA_MQTT §2: StatusCode derivado da qualidade e SourceTimestamp do *snapshot*. Os métodos de comando escrevem o bloco de comando Modbus. | UaExpert navega, lê, assina (*subscription*) e chama o método `SolicitarIrrigacao`. Escrita sem usuário autenticado é negada. | I05 |
| **RI-05** | O gateway publica no MQTT (Mosquitto com usuário/senha e ACL): telemetria JSON a cada 5 s, estado *retained* e alarmes por evento. Tópicos e *payloads* conforme INTEGRACAO_OPCUA_MQTT §3. | `mosquitto_sub` mostra mensagens válidas contra o JSON Schema do repositório. Cliente anônimo é recusado. | I06 |
| **RI-06** | Dashboard IIoT (Node-RED Dashboard 2.0) somente leitura: indicadores, gráfico de 24 h e lista de alarmes. Alerta externo (Telegram ou e-mail) PODE ser adicionado. | Acesso pelo celular na rede local, com atualização ≤ 5 s. | I07 |
| **RI-07** | Histórico: o gateway grava a telemetria (fase 1: SQLite) com exportação para CSV. É a fonte de dados da IA. | 24 h de dados sem lacuna maior que 15 s (exceto falha registrada). | I08 |
| **RI-08** | Simulador do ESP32 em Python (pymodbus) implementando o mapa v1, com cenários (solo secando, nível baixo, sensor falho) para desenvolver o SCADA **sem hardware**. | O SCADA funciona idêntico com o simulador e com o ESP32 (troca apenas de IP). | I01 |
| **RI-09** | Interoperabilidade demonstrada com um segundo cliente industrial: Elipse E3 Demo via OPC UA (ou, se indisponível, outro cliente OPC UA justificado no relatório). | Captura de tela + registro da sessão na pasta de evidências. | I09 |

---

## 4. IA aplicada ao manejo de irrigação — responsável: Pedro (apoio: Marcos)

| ID | Requisito | Critério de aceite | Testes |
|---|---|---|---|
| **RIA-01** | **Previsão de secagem:** a partir do histórico do índice do substrato entre irrigações, estimar a taxa de secagem (regressão por janela deslizante) e o **tempo previsto até o limiar seco**. Publicar em `sccp/v1/.../ia/previsao` e escrever no bloco consultivo Modbus (HR 64–67). | Erro absoluto médio (MAE) ≤ 30 min em ciclos de teste registrados, com o método de avaliação descrito no relatório. | A01 |
| **RIA-02** | **Detecção de anomalias:** regras + modelo não supervisionado (Isolation Forest ou z-score robusto) sobre Δíndice após a irrigação, duração da bomba e clima. Casos-alvo: bomba ligada sem subida de umidade (mangueira solta/entupida), sensor travado (variância ≈ 0) e deriva. | As três falhas provocadas em bancada são detectadas. Taxa de falso alarme registrada em 24 h normais. | A02 |
| **RIA-03** | A IA é **consultiva**: nunca comanda atuador diretamente. O ESP32 NÃO usa o bloco consultivo em decisões de proteção. | Revisão de código e teste: escrever valores absurdos no bloco consultivo não altera nenhuma saída. | U13 |

---

## 5. Hardware e bancada — responsável: Pedro

| ID | Requisito | Critério de aceite |
|---|---|---|
| **RH-01** | Montagem conforme PINAGEM v1 e `hardware/wokwi/diagram.json`: fonte de 12 V ≥ 6 A, buck de 5 V (lógica), buck de 9 V (bomba), MOSFET *logic-level* com pull-down de 10 kΩ e resistor de gate de 100 Ω, diodo de roda livre na bomba, relés com JD-VCC separado e fusíveis. | Checklist de PINAGEM §5 assinado com fotos. Bomba e relés desligados durante reset e boot. |
| **RH-02** | Nenhum condutor de 127/220 V em protoboard ou em montagem aberta. LED de 12 V no protótipo. | Inspeção visual antes de energizar. |
| **RH-03** | Caixa 40 × 40 × 60 cm com revestimento refletivo, exaustor, entrada de ar com tela, reservatório de 5 L e passagem de cabos. | Fotos e medidas registradas. |
| **RH-04** | Calibração da sonda em 3 pontos (ar, substrato seco, substrato saturado), N = 30 amostras por ponto, com média, desvio-padrão e hash do firmware. | Relatório em `docs/evidencias/calibracao/`. Os valores entram na NVS via bloco de calibração. |
| **RH-05** | Caracterização da bomba a 9 V: 5 ensaios de volume/tempo, vazão média ± desvio em mL/s. | Planilha + fotos. A constante de vazão do firmware passa a citar o ensaio. |

---

## 6. Requisitos não funcionais (todos)

| ID | Requisito |
|---|---|
| **RNF-01** | **Estado seguro:** saídas desligadas desde o reset, por hardware (pull-down) e por firmware (primeira instrução do `app_main`). A polaridade dos relés é configurável (`SCCP_RELAY_ACTIVE_LOW` no Kconfig), porque os módulos comuns são ativos em nível baixo. |
| **RNF-02** | **Autonomia:** o controle local continua sem rede ou notebook. Comandos remotos expiram (campo de duração). |
| **RNF-03** | **Tempos:** laço de controle de 100 ms. Polling do SCADA de 1 s. Latência comando SCADA → saída < 2 s. Amostra obsoleta: solo > 3 s, ar/substrato > 6 s. |
| **RNF-04** | **Rastreabilidade:** todo ensaio registra o *commit hash*, o `boot_id` e a revisão da configuração. |
| **RNF-05** | **Segurança de rede:** Modbus só na LAN de bancada. OPC UA com usuário/senha (fase 2: Sign & Encrypt). MQTT autenticado. Nenhuma porta exposta à Internet. **Nenhum segredo no repositório.** |
| **RNF-06** | **Testabilidade:** a lógica de controle fica em componente C puro (`components/sccp_core`), sem dependência de driver, testável no host (ESP-IDF *linux target* + Unity). Pelo menos 1 teste por transição de estado. |
| **RNF-07** | **Qualidade:** ESP-IDF v6.1, `-Wall` sem warnings novos, `clang-format` do repositório. Python com `ruff`. |
| **RNF-08** | **Documentação viva:** todo PR que muda comportamento atualiza o documento afetado (requisito, contrato ou pinagem). |

---

## 7. Expansões (só após o núcleo aceito)

| ID | Expansão | Gatilho |
|---|---|---|
| RX-01 | Nó remoto LoRa P2P (SX1276/RFM95, 915 MHz) com sonda de solo para uma segunda zona. Pinos VSPI reservados na PINAGEM. | Núcleo M3 aceito + rádio disponível. |
| RX-02 | TinyML no ESP32 (previsão de secagem na borda). | RIA-01 validado no notebook. |
| RX-03 | Sensor SHT3x (I2C) substituindo o DHT22. | Se o DHT22 mostrar deriva/erro de UR. |
| RX-04 | OPC UA com Sign & Encrypt e certificados. | Após RI-04. |

---

## 8. Marcos de entrega (milestones)

| Marco | Conteúdo | Requisitos |
|---|---|---|
| **M1 — Documentação acadêmica** | Etapa III (matriz + arquitetura) e Etapa IV (plano de negócios) | — |
| **M2 — Bancada base** | Montagem, calibração, firmware com aquisição + estado seguro + Modbus, SCADA com simulador | RH-01..05, RF-01..05, RF-10..12, RF-14, RI-01, RI-08 |
| **M3 — Integração completa** | Controle automático, IHM, telas e alarmes do SCADA, OPC UA, MQTT, dashboard e histórico | RF-06..09, RF-13, RF-15, RI-02..07, RI-09 |
| **M4 — IA e banca** | Previsão e anomalias, ensaios finais, relatório final e apresentação | RIA-01..03, testes F/I/A |

As datas dos marcos são definidas com o professor e registradas nas *milestones* do GitHub.
