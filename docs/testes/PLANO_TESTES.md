# Plano de testes v1

Os testes definem os módulos (orientação da disciplina: "testes de unidade como partes da arquitetura"). Cada *issue* cita os testes que precisa fazer passar. **Toda evidência registra** data, *commit hash*, `boot_id`, revisão da configuração e se a execução foi **simulada** ou **física**.

| Tipo | Onde roda | Ferramenta | Pasta |
|---|---|---|---|
| U — unidade | Computador (sem ESP32) | ESP-IDF *linux target* + Unity, sobre `components/sccp_core` | `firmware/test/` |
| I — integração | Notebook + simulador ou ESP32 | pymodbus, UaExpert, mosquitto_sub, SCADA-LTS | `integracao/testes/` |
| F — bancada | Hardware real | Multímetro, vídeo, logs CSV | `docs/evidencias/` |
| A — IA | Notebook | Python (pytest + notebook de avaliação) | `ia/` |

## Unidade (Vitor)

| ID | Cenário | Resultado esperado |
|---|---|---|
| U01 | Calibração: seco = saturado; pontos ausentes; leitura fora da faixa | Config rejeitada; índice saturado em 0/1000; sem calibração → `SEM_CALIBRACAO` e AUTO bloqueado |
| U02 | Driver retorna erro; amostra com idade > limite | `ERRO` imediato; `OBSOLETA` após 3 s (solo) / 6 s (ar, substrato); zero nunca entra na média |
| U03 | Índice cai abaixo do limiar seco com tudo válido | IDLE → DOSING por `dose_s` → ABSORPTION por `absorption_s` → novo pulso só se índice < alvo |
| U04 | Dose maior que o máximo; cota diária esgotada; mudança de dia | Desliga em `pump_max_on_s` → LOCKOUT; cota bloqueia até a meia-noite local |
| U05 | Nível baixo durante DOSING e em comando manual | Bomba desliga no mesmo ciclo; manual rejeitado com código 4; PARAR sempre aceito |
| U06 | T oscilando entre os limites; UR alta com T baixa; limites invertidos | Uma comutação por cruzamento; mínimo de 60 s; config com off ≥ on rejeitada |
| U07 | Janela 06:00–22:00; 20:00–04:00; início = fim; relógio inválido; rampa de 20 min | Estados e dimer corretos nas bordas (inclusive 23:59 → 00:00) |
| U08 | `boot_id` errado; sequência repetida igual/diferente; duração 0 ou acima do teto | Códigos 7, eco anterior, 3, 3 |
| U09 | VPD: (25 °C, 50 %) ≈ 1,584 kPa; (20 °C, 80 %) ≈ 0,468 kPa (0,4677); (30 °C, 70 %) ≈ 1,273 kPa | Erro ≤ 0,01 kPa (Tetens: es = 0,6108·exp(17,27·T/(T+237,3))) |
| U10 | Boot | Primeira ação: saídas = 0; comandos persistidos descartados |
| U11 | Codificação Modbus | Escalas, int16 negativo, 32 bits *hi/lo*, exceções 02/03 em endereço/tamanho inválido |
| U12 | NVS vazia/corrompida (CRC inválido) | Padrões seguros + alarme CONFIG + bomba bloqueada até calibrar |
| U13 | Valores absurdos no bloco consultivo da IA | Nenhuma saída muda |

## Integração (Marcos; I02 com Vitor)

| ID | Cenário | Resultado esperado |
|---|---|---|
| I01 | SCADA-LTS lendo o simulador e depois o ESP32 | Mesmos valores, unidades e qualidades; troca só de IP |
| I02 | Roteador desligado por 5 min | Controle local mantido; SCADA mostra comunicação perdida; reconexão sem reset |
| I03 | Revisão das 5 telas | Valor com qualidade ruim nunca aparece como normal |
| I04 | Provocar cada alarme | Registrado, exibido e reconhecido |
| I05 | UaExpert: navegar, ler, assinar, chamar `SolicitarIrrigacao`; anônimo tenta escrever | Funciona com usuário; escrita anônima negada |
| I06 | `mosquitto_sub` por 10 min + validação JSON Schema | 100 % das mensagens válidas; cliente anônimo recusado |
| I07 | Dashboard no celular | Atualiza em ≤ 5 s |
| I08 | 24 h de histórico | Sem lacuna > 15 s (exceto falha registrada); exporta CSV |
| I09 | Elipse E3 Demo como cliente OPC UA | Captura + registro da sessão |

## Bancada (Pedro, com Vitor)

| ID | Cenário | Resultado esperado |
|---|---|---|
| F01 | Desconectar o fio da boia com a bomba ligada | Bomba para em ≤ 1 s; alarme NIVEL_BAIXO |
| F02 | Desconectar DS18B20 e DHT22 | Qualidade ERRO em todas as camadas (ESP32, SCADA, OPC UA, MQTT) |
| F03 | LED desconectado com luz comandada | LUZ_NAO_CONFIRMADA em ≤ 35 s |
| F04 | Reset com a bomba ligada | Saída vai a 0 e não pulsa durante o boot (vídeo) |
| F05 | Navegação e ACK pela IHM | Todas as telas; ACK chega ao SCADA com origem BOTAO |
| F06 | Log CSV de 10 min | Importa sem erro em `salvar_serial.py` |

## IA (Pedro)

| ID | Cenário | Resultado esperado |
|---|---|---|
| A01 | Prever o minuto de cruzamento do limiar em ciclos registrados (validação temporal: treina no passado, testa no futuro) | MAE ≤ 30 min |
| A02 | Três falhas provocadas: mangueira solta (bomba sem efeito), sonda fora do substrato (travada), sonda movida (deriva) | As três detectadas; taxa de falso alarme em 24 h registrada |
