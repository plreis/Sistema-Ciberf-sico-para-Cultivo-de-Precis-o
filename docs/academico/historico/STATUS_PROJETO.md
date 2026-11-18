# Estado do SCCP — 17/11/2026

## Diagnóstico e prioridade

A Etapa III tem vencimento informado em 12/11/2026 às 23h59 e é a primeira entrega a recuperar. O envio permanece desconhecido. A indicação de entrega atrasada no Moodle foi informada pelo usuário e precisa ser confirmada na atividade. Os pesos informados são plano de negócios 30%, apresentações/arguições 20%, relatórios parciais 20% e relatório final/banca 30%, com mínimo de 60 pontos. Atrasos podem afetar a avaliação conforme regras do professor, ainda sem penalidade conhecida.

Existe proposta acadêmica PDF/ZIP na pasta oficina2. A data atual informada para I é 16/10; o PDF histórico registra datas anteriores. Para II, 29/10 está sujeito a confirmação. O vencimento de IV é desconhecido. Ver AUDITORIA_ACADEMICA.md.

## Inventário e classificação

| Requisito/elemento | Estado | Evidência e limite |
|---|---|---|
| ESP32/ESP-IDF/FreeRTOS | Parcialmente implementado | main.c contém três tarefas; execução atual no dispositivo pendente |
| ADC substrato GPIO34/canal6 | Implementado, mas não validado | Leitura e média de 16 amostras no código; calibração inconclusiva |
| Potenciômetro GPIO32/canal4 | Implementado, mas não validado | Comanda referência de PWM no firmware |
| PWM bomba GPIO25 | Implementado, mas não validado | LEDC 5kHz/10bits; validação elétrica pendente |
| Calibração 3188/1282 | Bloqueado por hardware ou decisão | 1282 foi descrito como ar na conversa e molhado no código |
| Vazão 1,2L/h | Bloqueado por hardware ou decisão | Constante e declaração no memorial; dados de ensaio ausentes nesta auditoria |
| Servidor HTTP/SQLite | Parcialmente implementado | bancada.py presente; banco tem zero lotes e um registro ambiental |
| Wi-Fi/BOOT no firmware atual | Planejado | Fluxo anterior descrito na conversa; ausente no main.c atual |
| Captura serial | Parcialmente implementado | salvar_serial.py espera cabeçalho CSV que o main.c atual não emite; grava arquivo CSV em modo w |
| DS18B20 | Bloqueado por hardware ou decisão | Disponibilidade informada pelo usuário; pino/alimentação e ligação não confirmados |
| Relé 1 exaustão | Bloqueado por hardware ou decisão | Função definida; tensão, polaridade, circuito e carga não confirmados |
| Relé 2 iluminação | Bloqueado por hardware ou decisão | Função definida; interface e driver não confirmados |
| Irrigação automática protegida | Planejado | Controle presente segue potenciômetro; faltam intertravamentos e tempo máximo |
| Fotoperíodo/histerese | Planejado | Contratos em especificação; não executados |
| Modbus TCP/SCADA | Planejado | Sem implementação identificada no firmware atual |
| OPC UA/IA/LoRa | Bloqueado por hardware ou decisão | Obrigatoriedade funcional precisa de esclarecimento acadêmico |
| LoRaWAN/nuvem | Fora do escopo atual | Expansões futuras sujeitas à confirmação de requisitos |
| Documentação I | Implementado e validado | PDF/ZIP existentes, validação documental histórica; envio desconhecido |

Nenhuma validação física nova foi realizada. A classificação de implementação refere-se ao código encontrado, sem inferir funcionamento pela descrição do memorial.

## Versionamento e baseline

Workspace e diretório ESP-IDF não são repositórios Git. A pasta acadêmica tem repositório com alterações locais, preservadas. A baseline de fontes auditadas está em evidencias/baseline_fontes.json com SHA-256. Ela identifica arquivos e não certifica funcionamento. Credenciais e sdkconfig não foram copiados para o pacote documental.

## Riscos e divergências

- PWM com fonte de 19V mantém pulsos de 19V, apesar da referência média de 9V; a proteção elétrica anunciada no memorial precisa de revisão.
- GND comum não demonstra isolamento galvânico.
- Falha de ADC não é tratada na função atual, e zero pode entrar na média. A desconexão analógica não pode ser diagnosticada com segurança apenas por limite de ADC.
- Faixa 0–100% saturada no software pode ocultar leitura fora da calibração; qualidade deve ser registrada separadamente.
- Bomba pode ser acionada após inicialização pelo potenciômetro sem bloqueio por nível ou limite de duração.
- DS18B20 substitui a referência ambígua DS18D21 do comentário; umidade do ar exige outro instrumento.
- Proposta anterior inclui umidificação, VPD, rádio e nuvem; sua implementação obrigatória não está confirmada.

## Bloqueios físicos

Pedro deverá identificar bomba, fonte, driver, diodo e correntes, fotografar ambas as faces do módulo de relés e fornecer marcações de alimentação/cargas. Verificação presencial da montagem continua necessária. Até então, documentos adotam GPIO34/32/25 como pinos confirmados no código e deixam as demais ligações pendentes.

## Validação executada nesta rodada

Compilação completa do firmware atual em cópia isolada aprovada (ESP-IDF v6.1), registrada em evidencias/compilacao_firmware.log. Análise sintática de bancada.py e salvar_serial.py aprovada. Inspeção SQLite somente leitura confirmou zero lotes e um registro ambiental. Compilação não valida comportamento físico ou segurança elétrica.
