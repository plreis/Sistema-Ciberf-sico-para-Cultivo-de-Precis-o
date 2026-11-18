# SCCP — plano de testes e evidências

Versão proposta 0.1, 17/11/2026. Não há execução física comprovada nesta rodada documental. IDs Rxx remetem à especificação. A inspeção estática do firmware é evidência de implementação, sem equivalência a teste na placa.

## Sequência e critérios

| ID | Requisitos | Modalidade e procedimento | Resultado esperado | Estado |
|---|---|---|---|---|
| T01 | R01–R14 | Congelar cópia/hashes de fontes e configuração; compilar ESP-IDF com saídas desconectadas | Build completo e artefato identificado | Pendente |
| T02 | R01,R12 | Unitário da conversão: extremos, intermediário, inversão, igualdade e fora de faixa | Referências iguais rejeitadas; índice monotônico e limitado; qualidade preservada | Planejado |
| T03 | R01,R03 | Injetar erro ADC, CRC 1-Wire e timeout no nível da aquisição | Sem publicar nova amostra válida; idade avança; qualidade erro/obsoleta | Planejado |
| T04 | R03 | Sensor real em temperatura estável e desconexão/reconexão | Log de comunicação, identificação, comparação com referência e falha detectada até timeout | Bloqueado por pinagem |
| T05 | R04,R11 | Simulação da histerese com valores abaixo/entre/acima dos limites e iguais aos limites | Liga no superior, desliga no inferior, mantém no intervalo | Planejado |
| T06 | R05,R14 | Simulação de janela normal, cruzamento da meia-noite, início=fim, UTC inválido e reset | Sem horário válido não liga automaticamente; transições corretas | Planejado |
| T07 | R02,R06,R11 | Simular nível baixo, sensor inválido, dose, absorção, limite máximo e manual | Bomba desliga/bloqueia no ciclo seguinte ao evento; limite não contornado | Planejado |
| T08 | R04,R05,R11 | Carga de baixa tensão, medir entradas e contatos durante energização, reset e falha | Relés no estado aprovado sem acionamento indevido | Bloqueado por elétrica |
| T09 | R12 | Três rodadas por condição da sonda, alimentação e profundidade fixas, 30 amostras por lote | ADC bruto preservado; faixa, média e dispersão calculadas; diferenças avaliadas | Pendente de bancada |
| T10 | R02,R12 | Bomba em circuito aprovado, medir V, I, volume, duração e altura; ≥3 repetições por comando | Vazão calculada com dispersão e condições; sem afirmar vazão constante fora do ensaio | Bloqueado por elétrica |
| T11 | R07 | Cliente Modbus com snapshot simulado conhecido, signed negativo e uint32 conhecido | Endereço/escala/ordem de palavras corretos no cliente | Planejado |
| T12 | R07,R10 | Escrita parcial, fora de faixa, endereço inválido, duplicata, sequência antiga, boot errado | Rejeição sem alteração parcial e sem repetir acionamento | Planejado |
| T13 | R07,R08 | Leitura concorrente com troca de snapshot e comandos | Cada resposta contém dados da mesma sequência; ACK consistente | Planejado |
| T14 | R08,R09 | SCADA com simulador, falha de rede e retorno | Tags, qualidade, alarme, histórico e reconexão coerentes | Planejado |
| T15 | R10,R11 | Desconectar notebook, reiniciar ESP e interromper alimentação em carga segura | AUTO local preserva política; manual expira; reset segue autoteste | Bloqueado por integração |
| T16 | R09,R13 | POST do mesmo lote duas vezes em banco descartável, salvar ambiente início/fim e CSV | Uma coleta por identidade; ambientes preservados; CSV reproduzível | Teste anterior relatado; reexecução pendente |
| T17 | R06–R11 | Demonstrar solo → controle → saída → Modbus → SCADA → histórico | Log correlacionado da cadeia completa e falhas documentadas | Bloqueado pelos anteriores |

## Registro obrigatório de execução

Cada execução deve criar um arquivo em `docs/evidencias/` com ID, data/hora e fuso, executor, hash do firmware, configuração relevante sem credenciais, equipamentos, ligações, condições iniciais, entradas aplicadas, saída esperada, saída observada, resultado (aprovado/reprovado/bloqueado), log bruto e imagens quando aplicáveis. Simulação e placa real devem ter identificadores separados. Não substituir logs históricos ao repetir um teste.

Limites quantitativos de erro térmico e repetibilidade da sonda serão definidos após identificar instrumento de referência e condições. Até essa definição, relatar números observados, sem aprovação de exatidão. Detecção de desconexão de entrada analógica não pode depender só de valor extremo: documentar quais falhas são detectáveis e quais exigem circuito adicional.

## Resultado efetivo desta auditoria documental

- Confirmados por leitura de fonte: GPIO34/32/25, ADC com 16 amostras, tarefas a 100/50/400 ms, PWM 5 kHz/10 bits, mutex.
- Confirmadas lacunas por inspeção: falhas de ADC/LEDC sem tratamento completo, ausência de timeout da bomba, temperatura, relés, relógio e Modbus no arquivo atual.
- Não executados aqui: compilação do firmware atual, gravação, ensaios físicos, integração SCADA e testes unitários planejados.
