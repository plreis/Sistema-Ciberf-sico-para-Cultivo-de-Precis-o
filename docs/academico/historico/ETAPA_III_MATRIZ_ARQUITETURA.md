# Etapa III — Matriz morfológica e arquitetura do SCCP

**Oficina de Integração 2 — UTFPR**  
**Professor:** Wagner Endo  
**Equipe:** Pedro, Vitor e Marcos  
**Data de revisão:** 17 de novembro de 2026

## 1. Objetivo e base técnica

Propõe-se uma arquitetura modular para o Sistema Ciberfísico para Cultivo de Precisão (SCCP), com irrigação, exaustão por temperatura, iluminação por fotoperíodo e supervisão industrial. O controlador adotado é o ESP32 DevKit V1 com ESP-IDF e FreeRTOS. A proposta prioriza uma zona de cultivo e mantém as proteções no controlador local.

A análise considera o código de bancada existente, o memorial acadêmico da Etapa I, o memorial executivo ampliado e as decisões atuais da equipe. O firmware inspecionado contém aquisição analógica, controle manual da bomba por potenciômetro e telemetria serial. A arquitetura descrita a seguir orienta a integração futura. A presença de código constitui evidência de implementação, enquanto a validação física depende de ensaios registrados.

## 2. Matriz morfológica

A matriz organiza funções, alternativas e escolhas. Cada escolha considera disponibilidade, continuidade do protótipo e possibilidade de verificação. A seleção dos GPIOs novos e dos módulos de potência depende da inspeção elétrica.

| Parâmetro | Alternativas consideradas | Escolha e justificativa |
|---|---|---|
| Umidade do substrato | Sonda capacitiva; sonda resistiva; referência gravimétrica | Sonda capacitiva V2.0.0 existente, acompanhada de calibração para o substrato. A referência gravimétrica pode apoiar validação futura. |
| Temperatura | DS18B20; termistor; sensor combinado de temperatura e umidade | DS18B20 fornecido pelo professor. Interface 1-Wire, identificação, verificação de comunicação e qualidade da leitura. |
| Controlador | ESP32/ESP-IDF; plataforma Arduino; CLP | ESP32/ESP-IDF e FreeRTOS, preservando a base de código e a organização em tarefas. CLP depende de aquisição e nova integração. |
| Irrigação | Temporização fixa; limiares com histerese e absorção; controle proporcional | Limiares com pulso limitado e intervalo de absorção. Facilita testar segurança e evita reagir continuamente ao atraso de distribuição da água. |
| Potência da bomba | Driver MOSFET; relé; módulo dedicado de motor | Driver separado compatível com bomba e PWM. O circuito existente precisa de inspeção de corrente, tensão, diodo e comportamento de partida. |
| Exaustão | Acionamento manual; histerese de temperatura; velocidade variável | Relé 1 com histerese e comando manual supervisionado. Permite uma demonstração objetiva de liga/desliga. |
| Iluminação | Temporizador de intervalo; fotoperíodo por relógio; ajuste de intensidade | Relé 2 ou habilitação compatível do driver, com fotoperíodo configurável. Sem relógio válido, manter iluminação desligada e indicar alarme. |
| Comunicação industrial | Modbus TCP; Modbus RTU; OPC UA na borda | Modbus TCP entre ESP32 e notebook, alinhado à proposta anterior. OPC UA pode ser acrescentado por gateway se exigido na demonstração. |
| Supervisão | SCADA-LTS; ScadaBR; painel próprio | SCADA-LTS como escolha preliminar, condicionada a instalação e teste de pontos Modbus. ScadaBR permanece alternativa a comparar. |
| Persistência | Apenas RAM; SQLite/CSV; histórico do SCADA | SQLite/CSV para ensaios e histórico do SCADA para operação. Configurações validadas devem ser persistidas no controlador. |
| Segurança operacional | Apenas software; proteções elétricas e lógicas; controlador dedicado | Proteções elétricas dimensionadas e intertravamentos locais. Comandos remotos passam pela mesma validação dos comandos locais. |
| Expansibilidade | Controlador central único; módulos por zona; telemetria LoRa | Contrato de dados por zona e módulos de software independentes. Rádio LoRa é uma expansão condicionada ao requisito acadêmico e ao hardware. |

A combinação selecionada mantém o controlador e a instrumentação já utilizados, acrescentando aquisição digital de temperatura e dois canais de atuação discreta. A escolha tecnológica não constitui comprovação de interoperabilidade ou desempenho industrial.

## 3. Estado observado e limites da evidência

| Elemento | Evidência disponível | Alcance atual |
|---|---|---|
| Sonda e potenciômetro | ADC1 canais 6 e 4, GPIO34 e GPIO32, presentes no código | Implementação existente; montagem e repetibilidade devem ser confirmadas. |
| Bomba | GPIO25, PWM LEDC de 5 kHz e 10 bits; controle pelo potenciômetro | Controle manual implementado; segurança elétrica e vazão dependem de ensaio. |
| FreeRTOS | Tarefas de sensores, bomba e serial, com mutex | Separação funcional implementada; comportamento temporal requer medição. |
| Calibração de solo | Constantes 3188 e 1282 no firmware | Referências a confirmar. O histórico anterior associou aproximadamente 1282 à condição no ar. |
| DS18B20 | Sensor confirmado pela equipe; comentário do código contém outra identificação | Driver, GPIO e montagem ainda pendentes. O sensor mede temperatura. |
| Relés | Módulo de dois canais informado pela equipe | Polaridade, alimentação, isolamento e compatibilidade lógica ainda pendentes. |
| Supervisão e Modbus | Arquitetura descrita no memorial | Integração executável e comunicação física ainda pendentes. |
| Coleta de bancada | Servidor Python, banco SQLite e registro serial presentes | Fluxo BOOT/Wi-Fi de versão anterior precisa ser reintegrado ou mantido em firmware de ensaio. |

O valor de 1,2 L/h consta no código e no memorial como vazão da bomba. Seu uso para dosagem exige registro do volume, tempo, alimentação, altura de elevação e mangueiras. A limitação de duty cycle com fonte de 19 V mantém pulsos na amplitude da fonte; a referência nominal de 9 V não substitui a verificação de compatibilidade elétrica da carga.

## 4. Decomposição modular e interfaces

| Módulo | Entrada | Saída e responsabilidade |
|---|---|---|
| Aquisição | ADC da sonda e potenciômetro; barramento 1-Wire | Amostra com valor, qualidade, sequência e instante monotônico. Validar retorno do driver e comunicação. |
| Configuração | Parâmetros locais ou remotos | Configuração versionada e validada, com limites e integridade antes da persistência. |
| Controle | Amostras, configuração, relógio e comandos | Estado dos atuadores e alarmes. Detém a autoridade exclusiva sobre as saídas. |
| Drivers de atuação | Comando aprovado pelo controle | PWM da bomba e níveis lógicos dos relés; aplicação do estado seguro. |
| Comunicação industrial | Requisições Modbus e estado do controlador | Snapshot consistente para leitura e fila de solicitações de comando. |
| Relógio | Sincronização e contador monotônico | Hora civil válida para fotoperíodo e duração monotônica para proteções. |
| Supervisão | Valores, qualidade, estados e alarmes | Sinótico, histórico, comandos autorizados e registro das alterações. |
| Coleta experimental | Lotes e contexto do ensaio | Persistência rastreável, CSV e estatísticas para comparação. |

O contrato de amostra deverá transportar valor, unidade, qualidade, sequência e tempo desde a aquisição. A qualidade assumirá valores como válida, desconectada, inválida ou desatualizada. Uma falha de comunicação não deve transformar a última leitura conhecida em leitura atual.

O contrato de comando deverá identificar origem, sequência, operação, valor solicitado e prazo de validade. O controlador responderá com aceite ou motivo de rejeição. A aquisição e a comunicação não escreverão diretamente nos pinos de atuação. A leitura de supervisão usará um snapshot protegido para evitar combinação de dados de instantes diferentes.

## 5. Diagramas de componentes e fluxo de dados

```mermaid
flowchart LR
 S[Sonda GPIO34 e potenciômetro GPIO32] --> A[Aquisição]
 T[DS18B20 / 1-Wire a definir] --> A
 A --> C[Controle local e proteções]
 CFG[Configuração validada e relógio] --> C
 C --> D[Drivers de atuação]
 D --> B[Bomba / GPIO25]
 D --> R1[Relé 1 / exaustão]
 D --> R2[Relé 2 / iluminação]
 C <--> M[Servidor Modbus TCP]
 M <--> SC[SCADA-LTS no notebook]
 SC --> H[Histórico e alarmes]
```

```mermaid
flowchart TD
 P[Processo físico] --> L[Leitura e validação]
 L --> Q[Valor + qualidade + tempo]
 Q --> E[Avaliação de limites e estado]
 U[Comando local ou SCADA] --> V[Validação e intertravamentos]
 V --> E
 E --> O[Aplicação da saída]
 O --> P
 E --> N[Snapshot de estado]
 N --> HIST[SCADA e histórico]
 Q --> EXP[Registro de ensaio e calibração]
```

O SCADA apresenta o estado comandado de cada atuador. A confirmação de vazão, rotação ou iluminação requer instrumentação ou observação do efeito físico. O gateway OPC UA, quando necessário, será acoplado no notebook e deverá preservar identificação, unidade, qualidade e timestamp dos dados.

## 6. Estados e tratamento de eventos

A arquitetura propõe um modo global e estados próprios de cada atuador. Essa composição permite manter iluminação e exaustão independentes do ciclo de irrigação.

| Estado/modo | Condição e ação |
|---|---|
| Inicialização | Aplicar saídas seguras antes de carregar parâmetros; validar configuração, sensores e relógio. |
| Bloqueado | Manter bomba desligada quando faltar referência válida, água ou condição elétrica liberada. Publicar motivo. |
| Manual supervisionado | Aceitar solicitação local/remota apenas dentro de limites e intertravamentos; manter tempo máximo. |
| Automático | Executar irrigação, histerese de exaustão e fotoperíodo segundo parâmetros validados. |
| Falha | Aplicar política por atuador, registrar causa e exigir condições válidas antes de rearmar. |
| Irrigação: repouso | Aguardar índice abaixo do limite inferior com dados válidos e reservatório disponível. |
| Irrigação: dosando | Acionar dentro do limite de tempo; interromper em falha, comando de parada ou término do pulso. |
| Irrigação: absorção | Desligar bomba durante intervalo configurado antes de avaliar nova irrigação. |

| Evento | Resposta planejada |
|---|---|
| Temperatura atinge limite superior | Ligar exaustão quando o sensor for válido e o canal estiver liberado. |
| Temperatura cai ao limite inferior | Desligar exaustão; exigir limite inferior menor que o superior. |
| DS18B20 desconectado ou comunicação inválida | Invalidar amostra, sinalizar alarme e aplicar política de falha térmica. A decisão de manter exaustão ligada ou desligada depende da carga e da avaliação elétrica. |
| ADC falha ou leitura fica inválida | Bloquear irrigação automática e preservar o motivo no histórico. Entrada analógica aberta exige critério experimental de diagnóstico. |
| Reservatório vazio | Desligar e bloquear bomba inclusive em modo manual. |
| Relógio inválido | Desligar iluminação automática e sinalizar indisponibilidade de horário. |
| Perda do notebook/rede | Manter controle local com parâmetros válidos; rejeitar comando remoto vencido. |
| Reinicialização | Partir com bomba e relés desenergizados até validação; não restaurar comando manual de acionamento. |
| Configuração incoerente | Rejeitar conjunto e manter última configuração válida. |

A política inicial é manter saídas desenergizadas no boot. A seleção elétrica de contatos e da polaridade dos relés deverá implementar esse requisito inclusive durante reset, antes da execução do firmware. A função de exaustão em falha de temperatura permanece decisão técnica pendente da inspeção da bancada.

## 7. Comunicação industrial e supervisão

Adota-se preliminarmente ESP32 como servidor Modbus TCP e SCADA-LTS como cliente. O mapa de registradores deverá separar medições somente de leitura, parâmetros graváveis e solicitações de comando. Deverá explicitar offsets de protocolo, representação inteira com escala, sinal, unidade, versão e ordem das palavras em valores de 32 bits.

O conjunto mínimo de pontos contempla temperatura, ADC, índice relativo do substrato, qualidade, idade da amostra, modo, estado comandado da bomba, exaustão, iluminação, alarmes, sequência e resultado do último comando. Os parâmetros incluem limites de umidade, duração máxima de irrigação, intervalo de absorção, limites térmicos e janela de fotoperíodo.

O SCADA deverá exibir valores desatualizados como tal e registrar mudanças de modo, parâmetros e alarmes. O comando manual usará confirmação de aceite e será submetido aos limites locais. A autorização na interface e a restrição da rede de bancada compõem o acesso operacional; o protocolo Modbus TCP básico requer proteção adicional quando exposto a redes externas.

SCADA-LTS permanece escolha de continuidade com os materiais da Etapa I. ScadaBR será alternativa se a instalação ou integração efetiva justificar a troca. A demonstração OPC deve ser confirmada com o professor; se requerida, será planejado gateway OPC UA com teste de leitura, qualidade e comando autorizado. IA, LoRa e LoRaWAN permanecem tópicos cujo caráter obrigatório deve ser confirmado para a entrega.

## 8. Plano de testes de unidade e integração

O desenho propõe extrair decisões de controle para funções que recebam amostras, configuração e tempo injetado. Isso permite testar transições sem energizar cargas. O ensaio físico será realizado após a inspeção elétrica.

| Teste | Entrada/estímulo | Resultado de aceite |
|---|---|---|
| U01 — calibração | Referências iguais, invertidas sem autorização ou ausentes | Rejeição da configuração e bloqueio do automático. |
| U02 — amostra inválida | Falha de driver, dado antigo ou desconexão digital | Qualidade inválida propagada e controle dependente bloqueado. |
| U03 — histerese | Temperatura sobe, oscila entre limites e cai | Uma transição em cada limite, sem comutação dentro da faixa. |
| U04 — irrigação | Solo seco válido, pulso e absorção | Desligamento no prazo máximo e proibição de novo pulso durante absorção. |
| U05 — manual | Comando com duração excessiva, intertravamento ou validade expirada | Rejeição; nenhuma escrita direta contorna proteção. |
| U06 — fotoperíodo | Janela comum, cruzamento da meia-noite, relógio inválido | Estado correto nas bordas; desligamento quando horário for inválido. |
| U07 — protocolo | Escalas, extremos, endereços inválidos e repetição | Codificação consistente e resposta definida sem duplicar acionamento. |
| U08 — reinício | Boot com comando antigo persistido | Saídas inicialmente seguras e comando manual antigo descartado. |
| I01 — SCADA | Leitura e escrita via cliente real | Valores, unidades, estados, aceite e alarmes coerentes. |
| I02 — falha de rede | Desconexão e reconexão | Controle local preservado; histórico identifica interrupção e recuperação. |
| F01 — bancada | Retirada de sensor, nível baixo e reset | Respostas físicas previstas registradas com condições e versão do firmware. |

A tabela define ensaios a executar. O resultado deverá registrar data, configuração, entrada, saída observada e evidência, distinguindo execução simulada e física. A compilação confirma compatibilidade do código com o ambiente utilizado, mas o aceite funcional exige os ensaios correspondentes.

## 9. Decisões pendentes e continuidade

A integração física depende da confirmação do GPIO e da alimentação do DS18B20; da tensão, polaridade e jumper do módulo de relés; das especificações do cooler e da iluminação; do circuito de potência da bomba; e da disponibilidade de sensor de nível. A iluminação será inicialmente avaliada com carga de baixa tensão ou interface de habilitação compatível.

A calibração exige reconciliar a identificação das condições associadas aos valores 3188 e 1282. O planejamento industrial exige confirmar com o professor quais demonstrações de OPC, IA e IIoT são obrigatórias. Essas decisões não alteram a decomposição modular apresentada, mas condicionam o fechamento das interfaces físicas e o cronograma de implementação.

A divisão proposta atribui a Pedro a coordenação técnica, inspeção elétrica e integração; a Vitor o firmware, os estados e as proteções; e a Marcos a comunicação e a supervisão. A distribuição depende de confirmação do grupo, com revisão documental conjunta.

## 10. Fontes do projeto

- Código de bancada SCCP, `main/main.c`, inspeção de 17/11/2026.
- Memorial da Etapa I, `oficina2/entrega/projeto/conteudo.tex`.
- Memorial executivo ampliado e documento de visão do projeto, arquivos locais.
- Roteiro da Etapa III e decisões funcionais de DS18B20, exaustão e iluminação fornecidos pela equipe em 17/11/2026.
