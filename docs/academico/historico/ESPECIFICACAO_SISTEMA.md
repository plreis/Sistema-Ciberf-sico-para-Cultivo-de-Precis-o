# SCCP — especificação de integração v0.1

Data de inspeção: 17/11/2026. Equipe: Pedro, Vitor e Marcos. Professor: Wagner Endo. Esta especificação propõe contratos para revisão da equipe; os contratos ainda não representam interfaces implementadas.

## 1. Evidência e limites da inspeção

O arquivo `/home/plreis/esp/Precision_Farm_PVT/Precision_Farm/main/main.c` contém ADC1 no GPIO34 (solo) e GPIO32 (potenciômetro), LEDC no GPIO25, três tarefas FreeRTOS e estado compartilhado com mutex. A média contém 16 amostras por canal. O controle atual usa o potenciômetro para determinar PWM; a leitura do solo é exibida em índice percentual. A instalação física não foi inspecionada nesta execução.

O código contém 3188 como referência seca e 1282 como molhada, mas o histórico informado pelo usuário associa aproximadamente 1282 ao ar. A configuração requer rastreabilidade experimental. O valor de vazão 1,2 L/h é uma constante, sem comprovação de ensaio na inspeção do código.

O comentário `DS18D21` não implementa um sensor. A identificação funcional atual fornecida pelo usuário é DS18B20. Não há driver 1-Wire, estados dos relés, Wi-Fi, Modbus ou comandos BOOT/HTTP nesse `main.c`. Há ainda retornos de aquisição ADC e atualização LEDC ignorados, ausência de idade das amostras e de limite temporal de bombeamento. O desligamento inicial do GPIO25 não impede posterior acionamento pelo potenciômetro após a inicialização.

## 2. Requisitos e aceite

| ID | Requisito | Critério de aceite proposto | Estado |
|---|---|---|---|
| R01 | Solo com ADC bruto, índice e qualidade | Dados brutos preservados, calibração identificada, falha ADC invalida índice | Parcialmente implementado |
| R02 | Potenciômetro e bomba manual | Comando limitado por proteção física e temporal aprovada | Parcialmente implementado |
| R03 | DS18B20 periódico | CRC/comunicação verificados, aquisição identificada e desconexão sinalizada | Bloqueado por hardware ou decisão |
| R04 | Exaustão no relé 1 | Liga/desliga com histerese configurável e comando manual limitado | Bloqueado por hardware ou decisão |
| R05 | Iluminação no relé 2 | Fotoperíodo, relógio válido e modo manual supervisionado | Bloqueado por hardware ou decisão |
| R06 | Irrigação automática | Só opera com solo válido, calibração aprovada e água disponível; timeout e absorção | Planejado |
| R07 | Modbus TCP | Mapa versionado, snapshots consistentes, escrita validada e ACK | Planejado |
| R08 | Supervisório | Temperatura, solo, três saídas, modos, alarmes, qualidade e conexão | Planejado |
| R09 | Histórico | Amostra/evento com identidade, horário e qualidade, exportável | Parcialmente implementado (bancada) |
| R10 | Controle autônomo | Perda do notebook mantém política local, comandos remotos expiram | Planejado |
| R11 | Segurança de boot/falha | Saídas entram em condição segura comprovada em bancada | Parcialmente implementado |
| R12 | Calibração rastreável | Referências vinculadas a logs, condições e versão de firmware | Bloqueado por hardware ou decisão |
| R13 | Coleta Wi-Fi/BOOT | Reenvio idempotente de lote e registro ambiental | Parcialmente implementado (servidor existente, cliente ausente do firmware atual) |
| R14 | Relógio e recuperação | UTC válido identificado; sem hora confiável, iluminação automática desabilitada | Planejado |
| R15 | Evidências acadêmicas | Entregas I–IV com rastreabilidade e comprovante após envio autorizado | Parcialmente implementado |

## 3. Módulos e responsabilidades

| Módulo proposto | Entradas | Saídas | Responsável proposto |
|---|---|---|---|
| `acquisition` | ADC, 1-Wire, nível | `SensorSnapshot` | Vitor |
| `calibration` | ADC e referências versionadas | Índice relativo e qualidade | Vitor; Pedro valida ensaio |
| `control` | Snapshot, configuração, comandos, relógio | `ActuatorDemand`, eventos, resultado de comando | Vitor |
| `outputs` | Demanda validada | PWM, níveis digitais e erros de driver | Vitor; Pedro valida elétrica |
| `config` | Parâmetros candidatos | Configuração validada e persistida | Vitor |
| `modbus` | TCP e snapshot | Leitura de dados, fila de solicitações ao controle | Marcos |
| `supervision` | Registradores e eventos | Sinótico, tendências, alarmes e solicitações | Marcos |
| `bench` | Lotes e registros ambientais | SQLite/CSV e relatório de calibração | Pedro |

Somente `control` autoriza mudanças nas saídas. O serviço Modbus enfileira solicitações, sem escrever diretamente em GPIOs. O driver de saída informa sucesso elétrico do comando, sem assumir confirmação de vazão, rotação ou iluminação.

O `SensorSnapshot` deve conter `boot_id`, sequência, instante monotônico, temperatura em centésimos de °C, ADC bruto, índice do substrato em décimos de %, nível e qualidade de cada canal. O UTC é opcional e acompanha um indicador de sincronização. O relógio monotônico governa duração e expiração mesmo sem rede.

Aquisição proposta: temperatura a cada 2 s; solo a cada 1 s; controle a cada 50 ms; polling do SCADA a cada 1 s. São parâmetros iniciais de projeto a validar. Temperatura fica obsoleta após 6 s sem sucesso, solo após 3 s. O SCADA considera conexão obsoleta após 5 s sem resposta. Snapshot completo é copiado sob mutex antes da codificação Modbus. Eventos e comandos usam filas limitadas com resposta explícita quando cheias.

## 4. Mapa elétrico preliminar

| Elemento | GPIO | Alimentação/interface | Condição para liberação |
|---|---|---|---|
| Sonda capacitiva | 34 no código | ADC1, sinal compatível com entrada | Conferir marcação, VCC, GND, AOUT e faixa medida |
| Potenciômetro | 32 no código | Cursor analógico | Conferir extremos e referência de terra |
| Bomba | 25 no código | PWM para driver separado | Medir fonte/corrente, verificar MOSFET, flyback e desligamento |
| DS18B20 | A definir após inspeção | 1-Wire; propor alimentação externa em três fios | Confirmar encapsulamento/pinagem, VDD, terra, pull-up e GPIO |
| Relé 1, exaustão | A definir | Entrada IN1 do módulo | Confirmar jumper JD-VCC/VCC, isolamento real, tensão e polaridade |
| Relé 2, iluminação | A definir | Entrada IN2 do módulo | Mesmas verificações, mais interface/corrente de partida da carga |
| Nível do reservatório | A definir | Sensor ainda não confirmado | Escolher dispositivo e política de falha |

A inscrição dos terminais do módulo de relés não basta para inferir seu circuito. O relatório de Pedro deverá incluir fotos frente/verso, marcação dos relés, jumpers, esquema das ligações e medições. Relés operam por liga/desliga. Alimentação de bobina e compatibilidade da entrada lógica devem ser verificadas separadamente. Ensaios iniciais usam cargas de baixa tensão aprovadas. Chaveamento de rede e quantum board ficam bloqueados até avaliação apropriada.

A relação 9/19 usada no PWM define duty médio aproximado. A amplitude dos pulsos continua vinculada à fonte de 19 V. Não existe evidência suficiente para declarar proteção de uma bomba nominal de 9 V com essa limitação. A arquitetura de alimentação será decidida após inspeção e medição.

## 5. Estados, eventos e prioridades

Estados globais propostos: `BOOT` → `SELF_TEST` → `READY`; falha impeditiva leva a `FAULT`; configuração/ensaio autorizado usa `MAINTENANCE`. Modo de cada atuador: `OFF`, `MANUAL`, `AUTO`. A bomba tem subestados `IDLE`, `DOSING`, `ABSORPTION`, `LOCKOUT`.

| Evento/condição | Ação |
|---|---|
| Boot/reset | Solicitar todas as saídas desligadas e descartar comandos anteriores; verificar estados físicos |
| Configuração inválida ou calibração ausente | Bloquear automático afetado e publicar alarme |
| Solo inválido/obsoleto, nível baixo/desconhecido | Interromper e bloquear bomba, inclusive comando remoto |
| Tempo máximo da bomba atingido | Desligar, registrar evento e entrar em bloqueio até avaliação |
| Temperatura ≥ limite superior | Em AUTO, ligar exaustão com sensor válido |
| Temperatura ≤ limite inferior | Em AUTO, desligar exaustão; exigir inferior < superior |
| Temperatura inválida | Alarme e desligamento de iluminação; exaustão desligada no protótipo de baixa tensão até decisão térmica |
| Horário dentro da janela | Iluminação AUTO ligada apenas com UTC/configuração válidos e permissivos |
| Relógio inválido | Iluminação AUTO desligada; alarmar e aguardar sincronização |
| Perda de rede | Controle AUTO local continua; comandos manuais remotos expiram |
| Reinício após falta de energia | Autoteste; bomba permanece desligada até permissivos; horário deve ser validado novamente |
| Comando manual remoto | Aceitar apenas com duração finita, modo e permissivos; retornar resultado |
| Reconexão | Sincronizar estado atual, sem repetir comandos de sessões anteriores |

A política de exaustão em falha térmica é provisória e exige confirmação de Pedro após conhecer a carga e o risco. Prioridade: proteção elétrica e falha impeditiva, parada explícita, limites de processo, comando manual, automático. Um comando de ligar nunca cancela intertravamento. O potenciômetro só atua em modo manual local explícito.

## 6. Contrato Modbus TCP v0.1 proposto

ESP32 servidor, notebook cliente, porta 502 e Unit ID 1 propostos. Unidade de endereço no protocolo é offset zero-based. `30001` representa input register offset 0; `40001` representa holding register offset 0. Configurar o SCADA conforme sua convenção, validando os dois primeiros pontos por teste conhecido. Valores 32 bits usam palavra alta primeiro, bytes de cada registrador na ordem Modbus. Temperatura usa `int16` em complemento de dois; os demais campos são `uint16` salvo indicação. Leitura FC04 e FC03. Escrita FC16 exclusivamente para blocos de parâmetros/comando; endereços e comprimentos divergentes são rejeitados.

### Input registers — snapshot de processo, somente leitura

| Offset | Referência | Campo | Escala/unidade |
|---:|---:|---|---|
| 0 | 30001 | Versão do mapa | 1 |
| 1 | 30002 | Temperatura | int16, °C × 100; validade em offset 4 |
| 2 | 30003 | Solo bruto | 0–4095 ADC |
| 3 | 30004 | Índice substrato | 0–1000, % × 10 |
| 4 | 30005 | Qualidade temperatura | 0 ausente, 1 válida, 2 erro, 3 obsoleta |
| 5 | 30006 | Qualidade solo | mesmo enum, 4 sem calibração |
| 6 | 30007 | Saídas comandadas | bits 0 bomba, 1 cooler, 2 luz |
| 7 | 30008 | Alarmes | bits 0 solo, 1 temperatura, 2 nível, 3 timeout bomba, 4 relógio, 5 saída, 6 configuração |
| 8 | 30009 | Estado global | 0 boot, 1 autoteste, 2 pronto, 3 falha, 4 manutenção |
| 9 | 30010 | PWM comandado | 0–1000, duty % × 10 |
| 10–11 | 30011–12 | Uptime | uint32, segundos |
| 12–13 | 30013–14 | Sequência snapshot | uint32 |
| 14–15 | 30015–16 | Boot ID | uint32; muda a cada inicialização |
| 16 | 30017 | Idade temperatura | segundos, saturação em 65535 |
| 17 | 30018 | Idade solo | segundos, saturação em 65535 |
| 18 | 30019 | Relógio válido | 0/1 |
| 19–20 | 30020–21 | UTC | uint32 Unix seconds; interpretar apenas com offset 18=1 |
| 21 | 30022 | Último comando, sequência | eco da solicitação |
| 22 | 30023 | Resultado comando | 0 nenhum, 1 aceito, 2 concluído, 3 inválido, 4 intertravado, 5 expirado, 6 ocupado |
| 23 | 30024 | Nível | 0 desconhecido, 1 disponível, 2 baixo |
| 24 | 30025 | Modos efetivos | bits 0–1 bomba, 2–3 cooler, 4–5 luz; 0 OFF, 1 MANUAL, 2 AUTO |
| 25 | 30026 | Estado bomba | 0 idle, 1 dosing, 2 absorption, 3 lockout |

Valores inválidos preservam último valor numérico para diagnóstico, mas qualidade muda imediatamente. SCADA deve exibir qualidade e idade e excluir esses valores de decisões. Timestamp representa snapshot; idade do canal informa frescor da aquisição. Um bit de saída expressa comando elétrico, sem feedback físico independente.

### Holding registers — configuração candidata

FC16 deve escrever o bloco inteiro offsets 0–10; validar todas as relações e aplicar atomicamente. FC03 retorna configuração efetiva. Configuração rejeitada mantém todos os parâmetros anteriores. Uma configuração confirmada é persistida com versão e integridade; corrupção leva a modo seguro.

| Offset | Referência | Campo | Validação |
|---:|---:|---|---|
| 0 | 40001 | Limiar seco | % × 10, 0–1000 |
| 1 | 40002 | Limiar úmido | % × 10, maior que seco |
| 2 | 40003 | Exaustão liga | int16, °C × 100, faixa operacional aprovada |
| 3 | 40004 | Exaustão desliga | int16, menor que liga |
| 4 | 40005 | Luz início UTC | minuto do dia, 0–1439 |
| 5 | 40006 | Luz fim UTC | minuto do dia, 0–1439; igual significa desligada |
| 6 | 40007 | Máximo bomba | segundos, 1 até teto de hardware aprovado |
| 7 | 40008 | Intervalo absorção | segundos, 1–65535 |
| 8 | 40009 | Duração dose | segundos, 1 até máximo bomba |
| 9 | 40010 | Duty da bomba AUTO | % × 10, até teto de hardware aprovado |
| 10 | 40011 | Revisão candidata | uint16 monotônica dentro da sessão |

Janela que cruza meia-noite é definida por início > fim. SCADA converte a hora local selecionada para UTC e informa a conversão ao operador. Limites elétricos absolutos são restrições locais aprovadas, inacessíveis ao comando comum do supervisório.

### Bloco de comando, offsets 32–38 (40033–40039)

FC16 escreve atomicamente sete palavras: boot ID alto, boot ID baixo, sequência, atuador (1 bomba, 2 cooler, 3 luz, 4 sistema), operação (0 parar, 1 manual ligar, 2 selecionar AUTO, 3 selecionar OFF, 4 reconhecer alarme), duração em segundos e argumento reservado igual a zero. Manual ligar exige duração positiva até limite aprovado, em todos os atuadores. `parar` tem prioridade. Reconhecer alarme não remove uma falha ainda ativa. Operações incompatíveis com o atuador são rejeitadas.

Reenvio da mesma sequência e mesmo conteúdo devolve o resultado anterior sem renovar duração. Mesma sequência com conteúdo diferente é rejeitada. Boot ID errado e sequência anterior são rejeitados. Após 65535 comandos, iniciar nova sessão de comando por procedimento a definir antes da implementação, sem wrap silencioso. O ACK do protocolo confirma recebimento técnico; os offsets 21–22 confirmam decisão do controlador.

Modbus TCP convencional exige rede local controlada. Permissões no SCADA e restrição de origem no gateway/rede devem ser configuradas antes de operação remota. A autorização de escrita deve ser ensaiada no ambiente real. Nunca publicar diretamente a porta do controlador na Internet.

## 7. Diagrama proposto

```mermaid
flowchart LR
    S[ADC solo / potenciômetro] --> A[Aquisição]
    T[DS18B20] --> A
    N[Nível] --> A
    A --> C[Controle e intertravamentos]
    R[Relógio e configuração] --> C
    C --> O[Drivers]
    O --> B[Bomba PWM]
    O --> E[Relé 1 / exaustão]
    O --> L[Relé 2 / luz]
    A --> M[Snapshot Modbus]
    C --> M
    M --> SC[SCADA-LTS]
    SC --> Q[Fila de comandos]
    Q --> C
    SC --> H[Histórico e alarmes]
```

## 8. Escopo acadêmico e expansão

SCADA, aquisição/monitoramento/controle e protocolo industrial fazem parte das exigências relatadas pelo usuário. Modbus TCP atende à proposta de protocolo industrial, mas o aceite da sugestão OPC precisa ser confirmado com o professor. Gateway OPC UA permanece opcional até essa resposta. IA e IIoT têm obrigatoriedade demonstrativa a confirmar; documentar pendência acadêmica em vez de marcar como entregue. LoRa/LoRaWAN, nuvem e dashboard próprio são expansão futura provisória. Umidade relativa e VPD exigem sensor adicional; DS18B20 fornece somente temperatura.

## 9. Critério de fechamento da arquitetura

Aprovação de contratos v0.1 pela equipe, inventário com pinos e alimentação liberados, evidências da calibração, estratégia de nível, política térmica de falha, requisitos OPC/IA/IIoT confirmados e demonstração de baseline. Até esses marcos, os tickets correspondentes permanecem bloqueados para atuação física.
