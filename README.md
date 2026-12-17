# SCCP — Sistema Ciberfísico para Cultivo de Precisão

Automação de cultivo com controle local em **ESP32 + FreeRTOS** e integração industrial: **Modbus TCP → SCADA-LTS**, **OPC UA**, **MQTT/IIoT** e **IA consultiva**. O protótipo é a **SCCP Box**: uma caixa de 40 × 40 × 60 cm com um tomateiro Micro-Tom.

Oficina de Integração 2 · Engenharia de Computação · UTFPR · Prof. Wagner Endo

![SCCP Box — protótipo conceitual](assets/prototipo_sccp_box.png)

## Equipe e papéis

| Quem | Papel | Começa por |
|---|---|---|
| **Pedro** | Arquiteto e integrador · hardware · calibração · IA | [`docs/requisitos/REQUISITOS.md`](docs/requisitos/REQUISITOS.md) §4–5, [`docs/hardware/`](docs/hardware/) |
| **Vitor** | Firmware ESP32 (aquisição, controle, Modbus, IHM) | [REQUISITOS §2](docs/requisitos/REQUISITOS.md#2-firmware-do-esp32--responsável-vitor), [CONTRATO_MODBUS](docs/arquitetura/CONTRATO_MODBUS.md), [PINAGEM](docs/hardware/PINAGEM.md), [`firmware/`](firmware/) |
| **Marcos** | Integração industrial (SCADA, gateway OPC UA/MQTT, dashboard, simulador) | [REQUISITOS §3](docs/requisitos/REQUISITOS.md#3-integração-industrial--responsável-marcos), [CONTRATO_MODBUS](docs/arquitetura/CONTRATO_MODBUS.md), [INTEGRACAO_OPCUA_MQTT](docs/arquitetura/INTEGRACAO_OPCUA_MQTT.md), [`integracao/`](integracao/) |

**Suas tarefas estão nas [Issues](../../issues)**, filtradas pela label do seu papel (`firmware`, `integracao`, `hardware`, `ia`, `docs`). Cada issue traz o requisito, os critérios de aceite e os testes que precisam passar. O "como fazer" é com você, desde que os contratos sejam respeitados.

### Progresso entregue no repositório

| Frente | Entregue | Ainda falta / depende de ambiente físico |
|---|---|---|
| **Vitor — firmware** | Núcleo puro de configuração/calibração/VPD; saída segura no reset; RF-01 em andamento (16 amostras ADC, conversão `adc_cali`, leitura da calibração NVS e qualidade); testes unitários iniciais | Gravação da calibração (RF-11/14), validação no ESP32 dessa versão, RF-02..15, servidor Modbus, OLED e Wi-Fi |
| **Marcos — integração** | Simulador Modbus v1 implementado e testado; SCADA-LTS em Docker com os 73 pontos do mapa (62 habilitados e 11 registradores somente de escrita desabilitados); alarmes gerais e de qualidade do solo testados | Ver o estado detalhado de RI-01..RI-09 abaixo; validação com o ESP32 físico ainda depende da bancada |

### Integração industrial — estado detalhado

| Requisito | Estado | O que falta para o aceite |
|---|---|---|
| **RI-01 — SCADA e mapa Modbus** | Parcial: SCADA-LTS está ativo, mapa v1 importado e leituras verificadas com o simulador. | Repetir a configuração a partir de uma instalação limpa e validar a troca do simulador pelo ESP32 quando houver hardware. |
| **RI-02 — Telas do SCADA** | Pendente. | Criar e revisar o sinótico, tendências, alarmes/eventos, parâmetros com escrita segura por bloco e confirmação, e diagnóstico. |
| **RI-03 — Alarmes** | Parcial: `nivel-baixo` acionou o alarme geral e `sensor-falho` acionou o detector de qualidade inválida. | Completar o aceite com registro e reconhecimento desses eventos; provocar e validar timeout da bomba, relógio inválido, luz não confirmada, temperatura fora da faixa e perda de comunicação por mais de 5 s. |
| **RI-04 — OPC UA** | Pendente; o fluxo Node-RED ainda é um esqueleto. | Implementar polling Modbus, espaço de endereços, qualidade/`SourceTimestamp` e método de comando autenticado; validar leitura, assinatura e rejeição de acesso anônimo. |
| **RI-05 — MQTT** | Pendente; há arquivos de configuração inicial, mas não o fluxo de publicação validado. | Implementar telemetria, estado e alarmes com autenticação/ACL; validar mensagens pelo JSON Schema e rejeitar clientes anônimos. |
| **RI-06 — Dashboard** | Pendente. | Criar dashboard somente leitura com indicadores, gráfico de 24 h e alarmes; verificar acesso local e atualização em até 5 s. |
| **RI-07 — Histórico** | Pendente. | Persistir telemetria em SQLite, exportar CSV e verificar 24 h de dados sem lacunas maiores que 15 s, exceto falhas registradas. |
| **RI-08 — Simulador** | Implementado e testado: cenários `normal`, `solo-secando`, `nivel-baixo` e `sensor-falho`; 13 testes de integração passaram. | Validar que o comportamento é equivalente ao ESP32 real, alterando apenas o endereço do dispositivo. |
| **RI-09 — Segundo cliente OPC UA** | Pendente. | Demonstrar a interoperabilidade com Elipse E3 Demo ou outro cliente OPC UA justificado e guardar as evidências da sessão. |

Comandos rápidos:

```bash
python -m pytest integracao/testes
python -m integracao.simulador.simulador --scenario normal
docker compose -f integracao/scada/docker-compose.yml up -d
docker compose -f integracao/gateway/docker-compose.yml up -d
```

## Entregas acadêmicas

| Etapa | Documento | Situação |
|---|---|---|
| I — Proposta | (fora deste repositório) | conferir comprovante no Moodle |
| II — Estudo SCADA | [`entregas/etapa_ii/`](entregas/etapa_ii/ETAPA_II_ESTUDO_SCADA.md) | rascunho; conferir envio no Moodle |
| **III — Matriz morfológica + arquitetura** | [PDF](entregas/etapa_iii/SCCP_Etapa_III_Matriz_Morfologica_Arquitetura.pdf) · [fonte HTML](entregas/etapa_iii/etapa_iii.html) | pronta para revisão → enviar no Moodle (atrasada, vencia em 12/11) |
| **IV — Plano de negócios (BMC + Lean Canvas)** | [PDF](entregas/etapa_iv/SCCP_Etapa_IV_Plano_de_Negocios.pdf) · [fonte HTML](entregas/etapa_iv/etapa_iv.html) | pronta para revisão |

Para regenerar os PDFs após editar o HTML, use o Chrome headless: `google-chrome --headless=new --no-pdf-header-footer --print-to-pdf=saida.pdf entregas/etapa_iii/etapa_iii.html`.

## Arquitetura em uma figura

![Arquitetura em camadas](entregas/etapa_iii/figuras/arquitetura_camadas.png)

**Regra de ouro:** o ESP32 é o único dono das saídas e das proteções. SCADA, gateway, dashboard e IA leem, configuram e recomendam, mas **nunca contornam um intertravamento**.

## Estrutura do repositório

```
docs/
  requisitos/REQUISITOS.md        ← O QUE implementar (RF, RI, RIA, RH, RNF) e como será aceito
  arquitetura/                    ← contratos: Modbus (MD + CSV), OPC UA/MQTT, JSON Schema
  hardware/                       ← pinagem, circuitos de potência, lista de materiais, checklist
  testes/PLANO_TESTES.md          ← testes U/I/F/A citados nas issues
  adr/                            ← decisões de arquitetura
  produto/                        ← visão, memorial, glossário
  evidencias/                     ← logs, fotos, calibração (sempre com commit hash)
  academico/historico/            ← versões anteriores (só consulta)
entregas/                         ← Etapas II, III e IV (HTML → PDF)
firmware/                         ← projeto ESP-IDF (baseline atual: bancada com 3 tarefas)
hardware/wokwi/                   ← diagram.json para simular e guiar a montagem
integracao/                       ← SCADA-LTS, gateway Node-RED, simulador, testes (Marcos)
ia/                               ← serviço de previsão e anomalias (Pedro)
ferramentas/                      ← bancada (coleta serial/HTTP), calibração do ADC, figuras
assets/                           ← imagens do produto
```

## Primeiros passos

1. **Clone num caminho sem acentos nem espaços**, por exemplo `~/sccp`. O GCC do ESP-IDF falha em caminhos como `~/Área de trabalho` (erro `cannot read spec file … picolibc.specs`).
   ```bash
   git clone https://github.com/plreis/Sistema-Ciberf-sico-para-Cultivo-de-Precis-o.git ~/sccp
   ```
2. **Firmware** (ESP-IDF v6.1):
   ```bash
   cd ~/sccp/firmware
   idf.py set-target esp32
   idf.py menuconfig      # SCCP → Wi-Fi (credenciais NUNCA vão para o git)
   idf.py build flash monitor
   ```
3. **Simular no Wokwi:** abra o repositório no VS Code com a extensão Wokwi e use *Wokwi: Select Config File* → `hardware/wokwi/wokwi.toml` (compile o firmware antes). Também dá para colar o `diagram.json` em wokwi.com, num projeto ESP32.
4. **Montagem física:** siga [`docs/hardware/PINAGEM.md`](docs/hardware/PINAGEM.md) e preencha o checklist §5 **antes** de energizar bomba, LED ou exaustor.

## Como contribuir

Leia [`CONTRIBUTING.md`](CONTRIBUTING.md): branch por issue, PR pequeno, revisão de outro integrante, documentação atualizada no mesmo PR, **nenhum segredo no repositório**.
