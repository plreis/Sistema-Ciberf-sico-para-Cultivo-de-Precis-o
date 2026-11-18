# Cultivo de Precisão — visão do projeto para a equipe

**Disciplina:** Oficina de Integração 2 — Engenharia de Computação, UTFPR  
**Atualização:** 17 de novembro de 2026  
**Nome de trabalho:** Sistema Ciberfísico para Cultivo de Precisão (SCCP)

## 1. O que queremos construir

Queremos desenvolver um sistema modular para acompanhar e automatizar uma unidade de cultivo em substrato, como um vaso, canteiro ou pequena estufa. O sistema deverá medir as condições do cultivo, irrigar conforme parâmetros configuráveis, acompanhar o ambiente e registrar as ações realizadas.

A proposta reúne hardware, firmware embarcado, comunicação industrial, supervisão e análise de dados. O protótipo começa com uma zona de cultivo e poderá ser ampliado para várias zonas com configurações próprias.

O ESP32 executará o controle local. Um notebook reaproveitado concentrará o supervisório, o histórico e os serviços de análise. A intenção é que a automação essencial continue funcionando mesmo quando o computador ou a rede estiverem indisponíveis, respeitando as condições de segurança definidas no firmware.

O problema que orienta o projeto é a dificuldade de acompanhar continuamente a necessidade de água e as condições ambientais do cultivo. Pretendemos tornar as decisões de manejo configuráveis e rastreáveis. Economia de água, melhora no desenvolvimento das plantas e viabilidade comercial serão resultados a avaliar com medições.

## 2. O que a proposta contempla

### Irrigação

- Ler um sensor capacitivo de umidade do substrato.
- Estabelecer referências de leitura para a terra efetivamente utilizada.
- Acionar uma minibomba para distribuir água, inicialmente em uma zona de cultivo.
- Definir limites de umidade, tempo máximo de acionamento e intervalo de absorção entre irrigações.
- Disponibilizar operação automática e comando manual supervisionado.
- Prever bloqueio por reservatório vazio e tratamento de leitura inválida.
- Registrar cada acionamento e, após caracterização da bomba, estimar o volume aplicado nas condições ensaiadas.

A versão automática deverá utilizar a resposta do substrato para decidir quando irrigar. O controle manual por potenciômetro já aparece no código atual e serve à caracterização da bomba e do circuito de acionamento.

### Ambiente e iluminação

A proposta acadêmica inclui temperatura e umidade relativa do ar, ventilação, exaustão, umidificação e iluminação por fotoperíodo. Os modelos dos sensores e a disponibilidade dos atuadores precisam ser consolidados pela equipe.

Na bancada atual do sensor de solo, temperatura e umidade do ar serão medidas com um instrumento separado e anotadas no início e no final de cada evento. A diferença entre os dois registros permitirá verificar quanto o ambiente variou durante a coleta.

Na integração futura, essas medidas poderão ser adquiridas automaticamente. A proposta também prevê o cálculo do déficit de pressão de vapor do ar (VPD), a partir de temperatura e umidade relativa, para complementar o acompanhamento climático. Os limites deverão considerar a espécie cultivada e sua fase de desenvolvimento.

### Supervisão e histórico

O operador deverá conseguir visualizar as condições atuais, consultar gráficos, ajustar parâmetros, alternar modos e acompanhar alarmes. O histórico deverá relacionar medidas, configurações e acionamentos, permitindo entender o que ocorreu antes e depois de uma irrigação.

## 3. Arquitetura planejada

| Camada | Elementos | Responsabilidade |
|---|---|---|
| Processo físico | Substrato, planta, reservatório e distribuição de água | Ambiente em que as medidas e atuações acontecem |
| Instrumentação | Sonda de solo, sensores ambientais e sensores adicionais | Aquisição das condições físicas |
| Atuação | Bomba, módulos de potência e, posteriormente, iluminação e climatização | Executar os comandos de manejo |
| Controle local | ESP32 DevKit V1, ESP-IDF e FreeRTOS | Ler sensores, validar condições e comandar saídas |
| Comunicação industrial | Modbus TCP pela rede local | Trocar medidas, estados e parâmetros com o supervisório |
| Supervisão | SCADA-LTS no notebook | Operação, gráficos, alarmes e histórico |
| Expansões | Gateway OPC UA, painel web, nuvem, telemetria remota e análise | Integrações e funcionalidades adicionais |

Fluxo principal previsto:

```text
Sensores → ESP32 → módulo de potência → bomba / demais atuadores
               ↕ Modbus TCP pela rede local
         Notebook com SCADA-LTS e histórico
               ↕ serviços de integração e análise
         Painel, alertas e expansões
```

O mapa Modbus deverá documentar nome, endereço, unidade, escala, qualidade e permissão de escrita de cada dado. Entre os pontos previstos estão umidade relativa do substrato, temperatura, umidade do ar, VPD, modo de operação, estado da bomba, alarmes e limites de controle. Os endereços definitivos ainda precisam ser acordados.

## 4. Hardware e código que temos neste momento

O hardware informado para a bancada é uma **ESP32 DevKit V1** e uma sonda **Capacitive Soil Moisture Sensor V2.0.0**. O código atual também contempla potenciômetro e saída para acionamento da bomba.

| Função | Ligação/configuração presente no código |
|---|---|
| Sinal analógico da sonda | GPIO34, ADC1 canal 6 |
| Cursor do potenciômetro | GPIO32, ADC1 canal 4 |
| Comando PWM da bomba | GPIO25, periférico LEDC |
| Resolução do ADC | 12 bits, valores de 0 a 4095 |
| Filtragem atual | Média de 16 amostras por canal |
| PWM configurado | 5 kHz, resolução de 10 bits |
| Comunicação disponível no firmware atual | Telemetria pelo monitor serial |

O `main.c` inspecionado organiza a execução em três tarefas FreeRTOS: aquisição dos sensores, controle da bomba e telemetria serial. As tarefas compartilham dados com proteção por mutex. O potenciômetro determina o comando aplicado à bomba; a leitura de solo é exibida como ADC, tensão estimada e índice percentual.

As ligações, o módulo de potência e os limites elétricos precisam ser conferidos na montagem real antes da validação de operação contínua. O comando da saída representa a solicitação feita pelo firmware; confirmar funcionamento físico exige observar ou medir a atuação correspondente.

### Pontos de calibração que precisam de conferência

O firmware atual contém os valores **3188 para a referência seca** e **1282 para a referência molhada**. Existe uma divergência a resolver: no log compartilhado anteriormente, a média próxima de **1282 foi descrita como uma leitura com a sonda no ar**. Precisamos confirmar se ocorreram novas coletas, mudanças de ligação ou outra condição experimental antes de adotar esses números como referências.

O percentual calculado será uma escala relativa do substrato associada às referências escolhidas. Uma medição de teor volumétrico de água exigiria uma calibração específica com referência independente.

O código também contém **1,2 L/h** como vazão nominal. O memorial local apresenta esse valor como medido, mas os registros brutos do ensaio não foram examinados para este documento. A equipe deve reunir volume coletado, duração, alimentação, altura de elevação e configuração de mangueiras para sustentar seu uso no cálculo de dosagem.

Há ainda uma configuração que relaciona uma fonte de **19 V** a um comando nominal de **9 V**, limitando o duty cycle. Essa relação precisa de revisão elétrica: limitar o duty cycle mantém pulsos com a amplitude da alimentação. A compatibilidade da bomba, do driver e das proteções deve ser verificada para essa forma de acionamento.

## 5. A bancada interativa de coleta

Foi desenvolvido um fluxo para orientar a calibração da sonda e guardar os resultados no computador:

1. O ESP32 conecta-se ao Wi-Fi e identifica uma sessão.
2. O monitor serial apresenta a condição a preparar.
3. O operador prepara a sonda e confirma a coleta pelo botão BOOT.
4. O ESP32 coleta um lote de 30 leituras e envia por HTTP ao servidor local.
5. O servidor registra o lote, permite preencher os dados ambientais e exporta CSV.
6. As medidas das diferentes condições são comparadas para definir referências de trabalho.

As condições previstas são **ar, terra seca, terra após 1 minuto de rega, terra após 10 minutos de rega e água**, quando a construção da sonda permitir a imersão da região sensora. Temperatura e umidade do ar serão registradas no início e no final do evento, junto com o volume usado na rega.

O servidor está implementado em Python, com persistência em SQLite, identificação de sessão e etapa, estatísticas por lote e proteção contra duplicação no reenvio. Ele pode apresentar referências da escala relativa usando terra seca e terra regada.

**Situação de integração:** esse fluxo foi implementado e testado anteriormente com dados simulados. O `main.c` atual passou a executar leitura de sensores, potenciômetro e PWM; a versão inspecionada não contém o envio HTTP nem o roteiro por BOOT. Para retomar a coleta interativa, será necessário integrar novamente essas funções ou manter um firmware próprio de calibração.

O banco local examinado em 17/11 estava sem lotes de coleta. Medidas eventualmente guardadas em arquivos seriais, planilhas ou outros computadores precisam ser reunidas pela equipe.

## 6. Roteiro para coletar medidas comparáveis

- Identificar sonda, substrato, recipiente, alimentação e configuração do firmware.
- Marcar a profundidade de inserção e manter o contato da sonda com a terra consistente.
- Registrar temperatura e umidade do ar antes de começar.
- Coletar a condição no ar com a sonda conectada, limpa e seca.
- Coletar a terra seca, descrevendo como essa condição foi preparada.
- Regar com volume conhecido, anotar o instante da rega e coletar nos tempos definidos.
- Fazer o teste em água apenas dentro do limite permitido pela sonda.
- Registrar temperatura e umidade do ar ao finalizar.
- Guardar todas as leituras e repetir o procedimento para avaliar a repetibilidade.

O registro deve conter, no mínimo, sessão, etapa, data/hora, sequência da amostra, ADC, volume de água, temperatura inicial/final, umidade do ar inicial/final e observações. Para comparar condições, serão avaliadas média, mínimo, máximo, dispersão e sobreposição entre as faixas.

A caracterização da bomba será um ensaio próprio, medindo volume coletado e tempo em condições conhecidas. Isso permitirá relacionar comando, vazão e duração de acionamento.

## 7. Integrações e possibilidades de expansão

Os documentos do projeto apresentam as seguintes frentes, que precisam ser priorizadas conforme o prazo e os componentes disponíveis:

| Frente | Ideia e condição para desenvolvimento |
|---|---|
| OPC UA | Disponibilizar dados por um gateway no notebook para integração com outros sistemas industriais |
| Dashboard web | Apresentar zonas, medidas, gráficos e comandos em uma interface própria |
| Supabase | Armazenar histórico remoto e organizar autenticação e permissões, caso a camada de nuvem seja adotada |
| Alertas por celular | Notificar falhas e eventos; há uma proposta de integração com WhatsApp/Baileys a avaliar |
| LoRa | Transmitir medidas de um ponto remoto para um receptor integrado ao supervisório |
| LoRaWAN | Evoluir a telemetria com gateway e servidor de rede apropriados |
| ESP-NOW | Alternativa mencionada para comunicação entre módulos locais |
| Análise de anomalias | Executar Isolation Forest em Python no notebook, usando histórico revisado e testes separados |
| Múltiplas zonas | Replicar módulos de controle com identificação, parâmetros e histórico por zona |

Na proposta acadêmica, a demonstração pretendida inclui uma zona funcional, supervisório, iluminação, atuação climática, ponto remoto LoRa e análise de anomalias. O desenvolvimento observado está concentrado na instrumentação e na bancada de irrigação. A equipe precisa fechar quais dessas entregas entrarão na demonstração da disciplina e quais ficarão para evolução.

## 8. Estado do projeto e próximas entregas

| Parte | Estado conhecido em 17/11/2026 | Próxima ação |
|---|---|---|
| Proposta acadêmica | Memorial e material para Overleaf preparados | Alinhar escopo final e responsabilidades |
| Leitura da sonda | Código presente e leituras seriais compartilhadas | Confirmar referências com ensaio documentado |
| Potenciômetro e PWM | Implementação presente no firmware atual | Conferir circuito e validar acionamento físico |
| Servidor de bancada | Código presente; integração testada anteriormente com dados simulados | Retomar coleta real e reunir registros |
| Roteiro BOOT/Wi-Fi | Implementado em uma versão anterior | Reintegrar ao firmware ou recuperar versão de calibração |
| Controle automático de irrigação | Previsto na proposta | Implementar lógica, limites e bloqueios após caracterização |
| Modbus TCP e SCADA-LTS | Integração prevista | Definir mapa, configurar pontos e testar comunicação |
| Clima e iluminação | Funções previstas | Confirmar dispositivos e implementar aquisição/atuação |
| OPC UA, nuvem e telemetria remota | Propostas de integração | Selecionar entregas e validar interfaces |
| IA de anomalias | Aplicação proposta | Formar histórico e definir avaliação |

Sugestão de sequência de trabalho:

1. Conferir a montagem elétrica e consolidar a lista de componentes.
2. Organizar os registros existentes e repetir a calibração da sonda quando necessário.
3. Caracterizar a bomba e verificar as proteções.
4. Implementar irrigação automática com limites, intervalo de absorção e bloqueio por nível baixo.
5. Integrar Modbus TCP e SCADA-LTS com histórico e alarmes.
6. Acrescentar as funções ambientais e as expansões escolhidas para a entrega.
7. Demonstrar o funcionamento integrado, incluindo perda de comunicação, reinicialização e tratamento de falhas.

## 9. Como dividir o trabalho

A distribuição de integrantes ainda precisa ser combinada. Uma divisão possível é:

- **Hardware e bancada:** montagem, alimentação, sensores, potência, hidráulica e medições físicas.
- **Firmware:** aquisição, calibração, tarefas FreeRTOS, controle, bloqueios e comunicação.
- **Supervisório e dados:** Modbus, SCADA-LTS, histórico, exportação e visualização.
- **Validação e documentação:** protocolos de ensaio, organização dos resultados, memorial e apresentação.

Cada frente deverá entregar evidências que possam ser usadas pelas demais: pinagem e esquemas, código e configuração, mapa de registradores, logs e resultados dos testes. O grupo também precisa definir a espécie/substrato do ensaio, os componentes disponíveis, os responsáveis e o cronograma.

## 10. Materiais existentes

- **Projeto ESP-IDF de trabalho:** `/home/plreis/esp/Precision_Farm_PVT/Precision_Farm`.
- **Firmware atual:** `main/main.c`.
- **Servidor da bancada:** `bancada.py`.
- **Banco de dados de coleta:** `bancada.sqlite3`.
- **Script adicional de registro serial:** `salvar_serial.py`.
- **Memorial ampliado:** `MEMORIAL_EXECUTIVO_CULTIVO_PRECISAO.md`.
- **Material acadêmico:** pasta da disciplina `oficina2`, com fontes LaTeX e entregáveis em `entrega`.

Os caminhos acima se referem ao computador usado no desenvolvimento. Este documento foi consolidado a partir da proposta acadêmica, do memorial local, do código inspecionado e das decisões de bancada discutidas até esta data. O estado de cada funcionalidade deve ser atualizado conforme os testes e as decisões do grupo.
