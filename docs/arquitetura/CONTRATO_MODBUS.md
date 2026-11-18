# Contrato Modbus TCP — mapa v1

**Dono do contrato:** arquiteto (Pedro). **Implementam:** Vitor (servidor no ESP32) e Marcos (SCADA, gateway e simulador).  
**Fonte para ferramentas:** [`mapa_modbus_v1.csv`](mapa_modbus_v1.csv). Este documento explica as regras e o CSV traz cada registrador. Se os dois divergirem, vale o CSV, e a divergência é bug de documentação.

Este mapa substitui o rascunho v0.1 da `ESPECIFICACAO_SISTEMA.md` (agora em `docs/academico/`). Ele acrescenta ar/VPD, substrato, LDR, dimerização, IHM, calibração e o bloco consultivo da IA.

## 1. Convenções

| Item | Regra |
|---|---|
| Papel | ESP32 = **servidor** (escravo). SCADA-LTS, gateway Node-RED e simulador = clientes. |
| Endereço | Porta TCP **502**, Unit ID **1**, rede local de bancada. |
| Endereçamento | **Offset zero-based** no protocolo. "30001" e "40001" são só referência humana (offset 0). No SCADA-LTS, use o campo *offset (based 0)*. |
| Leitura | FC04 (input registers, processo) e FC03 (holding registers, configuração efetiva). |
| Escrita | **Somente FC16** e **somente blocos completos**: configuração 0–15, comando 32–38, calibração 48–51 e consultivo 64–67. Qualquer outro endereço ou tamanho → exceção 02/03, sem efeito. |
| Inteiros | `uint16`, salvo quando marcado `int16` (complemento de dois). Escalas inteiras: ‰ = % × 10, °C × 100, kPa × 1000. |
| 32 bits | Palavra **alta primeiro** (`*_hi`, depois `*_lo`). Bytes de cada registrador em ordem Modbus (big-endian). |
| Snapshot | Os IR 0–41 são copiados **de uma vez, sob mutex**, a cada ciclo de aquisição. Uma leitura FC04 de 0–41 nunca mistura instantes diferentes. |
| Valor inválido | Mantém o último número para diagnóstico, mas a **qualidade muda na hora**. Cliente nenhum usa um valor cuja qualidade ≠ `VALIDA` para decisão ou exibição "normal". |

**Qualidade (enum comum):** `0 AUSENTE` · `1 VALIDA` · `2 ERRO` · `3 OBSOLETA` · `4 SEM_CALIBRACAO`. O mapeamento para OPC UA e MQTT está em [INTEGRACAO_OPCUA_MQTT.md](INTEGRACAO_OPCUA_MQTT.md#4-mapeamento-de-qualidade).

## 2. Input registers (FC04) — processo, somente leitura

| Offsets | Grupo | Conteúdo |
|---|---|---|
| 0–5 | Sistema | versão do mapa, estado global, alarmes (bits), saídas (bits), modos, subestado da bomba |
| 6–9 | Substrato | ADC bruto, mV calibrado, índice ‰, qualidade |
| 10–14 | Ar | temperatura, UR, qualidade, VPD, qualidade do VPD |
| 15–16 | Substrato T | temperatura do DS18B20, qualidade |
| 17–19 | Luz e nível | LDR, qualidade, nível do reservatório |
| 20–21 | Atuação | duty da bomba ‰, dimerização do LED ‰ |
| 22–25 | Atualidade | idade das amostras (s), relógio válido |
| 26–33 | Tempo e identidade | UTC, *uptime*, sequência do snapshot, boot ID (todos 32 bits) |
| 34–36 | Comando | eco da sequência, resultado, origem |
| 37–41 | Contadores | segundos de bomba no dia, pulsos no dia, revisão da configuração, ID da calibração, água estimada (mL) |

Detalhe, escala e enums: CSV.

## 3. Holding registers (FC03/FC16)

### 3.1 Bloco de configuração — offsets 0–15 (escrita atômica de 16 palavras)

1. O cliente lê 0–15 (FC03), altera os campos e escreve **o bloco inteiro** com `config_rev_candidate` = revisão efetiva + 1.
2. O ESP32 valida **todas** as relações: `wet > dry`, `fan_off < fan_on`, `dose ≤ pump_max ≤ 120`, faixas do CSV etc.
3. **Válido:** aplica atomicamente, persiste em NVS com CRC e passa a publicar `config_rev` (IR 39) = candidata. **Inválido:** responde exceção 03 e **nada muda**.
4. Os tetos elétricos (duty máximo físico, `pump_max_on_s ≤ 120`) são constantes de firmware e **não podem ser alterados** pelo supervisório.

### 3.2 Bloco de comando — offsets 32–38 (escrita atômica de 7 palavras)

| Campo | Regra |
|---|---|
| `boot_id` (32–33) | Precisa ser igual ao IR 32–33. Diferente → resultado `7 BOOT_ID_INCORRETO`. Isso impede que um comando antigo seja reaplicado após reset. |
| `seq` (34) | Precisa ser maior que a última aceita na sessão. Reenvio da **mesma** sequência com o **mesmo** conteúdo devolve o resultado anterior sem renovar a duração (idempotência). Mesma sequência com conteúdo diferente → `3 INVALIDO`. |
| `actuator`/`operation` | `PARAR` sempre tem prioridade e nunca é bloqueado. `LIGAR_MANUAL` exige `duration_s > 0` e ≤ limite do atuador. `ENTRAR_MANUTENCAO` só com todas as saídas desligadas. |
| Resultado | O ACK do protocolo diz apenas "recebi". A **decisão** sai no IR 35 (`last_cmd_result`) em ≤ 1 ciclo de controle. O cliente DEVE conferir IR 34 = `seq` antes de interpretar o IR 35. |

### 3.3 Bloco de calibração — offsets 48–51

Aceito **somente no estado MAINTENANCE** (senão, exceção 03). Os valores são em mV (pós-`adc_cali`) e vêm do ensaio RH-04. O `cal_id` aponta para o relatório em `docs/evidencias/calibracao/`.

### 3.4 Bloco consultivo da IA — offsets 64–67

Escrito pelo gateway/serviço de IA e exibido no SCADA/IHM. **O firmware NÃO usa esses valores em proteções ou decisões de acionamento** (RIA-03). Escrita sempre aceita se o bloco estiver completo.

## 4. Taxas e tempos

| Item | Valor |
|---|---|
| Polling do SCADA e do gateway | 1 s (FC04 0–41 numa única requisição) |
| Timeout do cliente | 1 s; 3 falhas seguidas = comunicação perdida → alarme no SCADA (RI-03) |
| Conexões TCP simultâneas | pelo menos 2 (SCADA + gateway) |
| Latência comando → saída | < 2 s (RNF-03) |

## 5. Segurança

Modbus TCP não tem autenticação nem criptografia. Por isso: somente LAN de bancada, sem *port forwarding*. As escritas no SCADA ficam restritas a usuários com permissão, e o gateway só repassa comandos OPC UA/MQTT de usuários autenticados. O ESP32 valida tudo de novo, porque **o controlador nunca confia no cliente**.

## 6. Versionamento

`map_version` (IR 0) = 100 para a v1.00. Mudança compatível (novo registrador em área livre) → 101, 102… Mudança incompatível → 200, com PR revisado por Vitor e Marcos e atualização do SCADA, do gateway, do simulador e deste documento **no mesmo PR**. Endereços nunca são reaproveitados com outro significado.
