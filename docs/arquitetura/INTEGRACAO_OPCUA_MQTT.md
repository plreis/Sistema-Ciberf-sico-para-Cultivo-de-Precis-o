# Integração OPC UA e MQTT — gateway v1

**Implementa:** Marcos (RI-04, RI-05, RI-06, RI-07). **Revisa:** Pedro.  
**Origem dos dados:** somente o ESP32 via Modbus ([CONTRATO_MODBUS.md](CONTRATO_MODBUS.md)). O gateway **não inventa** dados nem decide acionamento: ele traduz protocolos e preserva qualidade e tempo.

## 1. Papel do gateway (Node-RED no notebook)

```
ESP32 ──Modbus TCP (1 s)──► Node-RED ──► Servidor OPC UA (opc.tcp://<notebook>:4840/sccp)
                               │──────► Mosquitto (MQTT 1883, autenticado)
                               │──────► SQLite (histórico) ──► serviço de IA (Python)
                               ◄────── comandos OPC UA (métodos) / MQTT (tópico cmd) ──► bloco de comando Modbus
```

Pacotes sugeridos: `node-red-contrib-modbus`, `node-red-contrib-opcua` (servidor), nós MQTT nativos, `@flowfuse/node-red-dashboard` e `node-red-node-sqlite`. As versões ficam **fixadas** em `integracao/gateway/package.json`. Os fluxos são exportados em `integracao/gateway/flows.json`, sem credenciais (use `credentials` do Node-RED + `.env` ignorado pelo git).

## 2. Espaço de endereços OPC UA

Namespace URI: `urn:utfpr:sccp:v1` (índice dinâmico, normalmente `ns=1`). NodeIds do tipo *string* espelham o caminho.

```
Objects
└── SCCP
    ├── Sistema
    │   ├── Estado            (Int32 enum, RO)        ← IR1
    │   ├── Alarmes           (UInt16 bits, RO)       ← IR2
    │   ├── BootId            (UInt32, RO)            ← IR32–33
    │   ├── Uptime            (UInt32 s, RO)          ← IR28–29
    │   ├── RelogioValido     (Boolean, RO)           ← IR25
    │   └── ComunicacaoOk     (Boolean, RO)           ← calculado pelo gateway (falha Modbus = false)
    └── Zona01
        ├── Substrato
        │   ├── Indice        (Double %, RO)          ← IR8 × 0,1
        │   ├── TensaoSonda   (Double mV, RO)         ← IR7
        │   └── Temperatura   (Double °C, RO)         ← IR15 × 0,01
        ├── Ar
        │   ├── Temperatura   (Double °C, RO)         ← IR10 × 0,01
        │   ├── UmidadeRelativa (Double %, RO)        ← IR11 × 0,1
        │   └── VPD           (Double kPa, RO)        ← IR13 × 0,001
        ├── Luz
        │   ├── LeituraLDR    (UInt16, RO)            ← IR17
        │   └── Dimer         (Double %, RO)          ← IR21 × 0,1
        ├── Reservatorio
        │   └── Nivel         (Int32 enum, RO)        ← IR19
        ├── Atuadores
        │   ├── Bomba      { Ligada (Boolean), Modo (Int32), Estado (Int32), Duty (Double %) }
        │   ├── Exaustor   { Ligado (Boolean), Modo (Int32) }
        │   └── Iluminacao { Ligada (Boolean), Modo (Int32) }
        ├── Parametros        (variáveis RW com permissão de escrita; o gateway monta o bloco 0–15 completo)
        ├── IA
        │   ├── MinutosAteSeco (UInt16, RO)           ← HR65
        │   └── EscoreAnomalia (Double %, RO)          ← HR66 × 0,1
        └── Metodos
            ├── SolicitarIrrigacao(duracao_s: UInt16) → resultado: Int32
            ├── Parar(atuador: Int32) → resultado: Int32
            ├── SelecionarModo(atuador: Int32, modo: Int32) → resultado: Int32
            └── ReconhecerAlarmes() → resultado: Int32
```

**Regras:**
- `SourceTimestamp` = UTC do *snapshot* (IR 26–27) quando `RelogioValido`. Senão, o horário de recepção do gateway, com `StatusCode` *Uncertain*.
- Os métodos **preenchem `boot_id` e `seq`**, escrevem o bloco 32–38 e aguardam o IR 34/35 (timeout de 2 s). O resultado do método é o código de `last_cmd_result`.
- Escrita e métodos exigem usuário autenticado (perfil `operador`). O usuário anônimo é somente leitura.

## 3. Tópicos e mensagens MQTT

Raiz: `sccp/v1/{site}/{zona}` → no protótipo, `sccp/v1/utfpr/zona01`.

| Tópico | Direção | QoS / retain | Conteúdo |
|---|---|---|---|
| `…/telemetria` | gateway → | 0 / não | JSON a cada 5 s (abaixo) |
| `…/estado` | gateway → | 1 / **sim** | estado global, modos, saídas e comunicação; publicado em mudança e a cada 60 s |
| `…/alarmes` | gateway → | 1 / não | evento `{ts, alarme, ativo, origem}` a cada transição |
| `…/ia/previsao` | IA → | 1 / sim | `{ts, minutos_ate_seco, taxa_secagem_pm_h, modelo, versao}` |
| `…/ia/anomalia` | IA → | 1 / não | `{ts, escore, flags[], explicacao}` |
| `…/cmd` | → gateway | 1 / não | `{seq_cliente, atuador, operacao, duracao_s, argumento}`; o gateway responde em `…/cmd/resultado` |

**Telemetria (exemplo):**

```json
{
  "ts": "2026-11-18T14:05:10Z", "boot_id": 3141592, "seq": 18273,
  "estado": "READY",
  "solo":      { "indice_pct": 42.1, "mv": 1645, "q": "VALIDA",   "idade_s": 0 },
  "ar":        { "t_c": 24.52, "ur_pct": 65.0, "vpd_kpa": 1.075, "q": "VALIDA", "idade_s": 1 },
  "substrato": { "t_c": 22.90, "q": "VALIDA" },
  "luz":       { "ldr": 3120, "dimer_pct": 80.0, "q": "VALIDA" },
  "nivel": "OK",
  "saidas":    { "bomba": false, "exaustor": true, "luz": true },
  "modos":     { "bomba": "AUTO", "exaustor": "AUTO", "luz": "AUTO" },
  "bomba":     { "estado": "ABSORPTION", "s_hoje": 48, "pulsos_hoje": 6 },
  "alarmes": []
}
```

O JSON Schema correspondente fica em [`telemetria.schema.json`](telemetria.schema.json) e é usado no aceite de RI-05.

**Segurança do broker:** `allow_anonymous false`, arquivo de senhas e ACL. O `gateway` publica em `sccp/v1/#`. O `dashboard` só assina. A `ia` publica só em `…/ia/#`. O `operador` pode publicar em `…/cmd`. O broker escuta apenas na LAN.

## 4. Mapeamento de qualidade

| Modbus (enum) | OPC UA StatusCode | MQTT `q` | SCADA / dashboard |
|---|---|---|---|
| 1 VALIDA | `Good` | `VALIDA` | valor normal |
| 3 OBSOLETA | `Uncertain_LastUsableValue` | `OBSOLETA` | valor em cinza + ícone de relógio |
| 4 SEM_CALIBRACAO | `Uncertain_SensorNotAccurate` | `SEM_CALIBRACAO` | valor em âmbar + aviso "calibrar" |
| 2 ERRO | `Bad_SensorFailure` | `ERRO` | "—" em vermelho + alarme |
| 0 AUSENTE | `Bad_NoCommunication` | `AUSENTE` | "—" + alarme |
| *(falha Modbus no gateway)* | `Bad_NoCommunication` em todos os nós | `estado.comunicacao=false` | banner "ESP32 sem comunicação" |

Esse mapeamento é **parte do contrato**. A demonstração do professor depende de mostrar que um sensor desconectado aparece como ruim em todas as camadas, e não como "0".
