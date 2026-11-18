# Pinagem e circuitos — hardware v1

**Responsável:** Pedro (RH-01..05). **Placa:** ESP32 DevKit V1 (30 pinos).  
**Simulação/guia de montagem:** [`hardware/wokwi/diagram.json`](../../hardware/wokwi/diagram.json). No Wokwi as cargas aparecem como LEDs. Os circuitos reais de potência estão na seção 3.

> **Regra zero:** nenhum fio de 127/220 V na bancada. Tudo funciona a partir de uma fonte de 12 V fechada e certificada. Se algum dia uma luminária de rede entrar no projeto, o chaveamento será feito por módulo fechado e certificado, nunca em protoboard.

## 1. Mapa de GPIO

| GPIO | Função | Direção / periférico | Ligação | Observações |
|---|---|---|---|---|
| 34 | Sonda capacitiva v2.0 (AOUT) | ADC1_CH6, só entrada | AOUT → 34; VCC 3V3; GND | Mantido da bancada. Alimentar a sonda com **3,3 V** para a saída não passar de ~3 V. |
| 35 | LDR (confirmação de luz) | ADC1_CH7, só entrada | AO do módulo → 35 | Instalar perto da copa, voltado para o LED. |
| 32 | Potenciômetro de manutenção | ADC1_CH4 | cursor → 32; extremos 3V3/GND | Só atua no estado MAINTENANCE. |
| 4 | DS18B20 (temperatura do substrato) | 1-Wire (RMT) | DQ → 4; **4,7 kΩ DQ↔3V3** | Sonda à prova d'água. Vermelho=VDD, preto=GND, amarelo=DQ (conferir no seu cabo). |
| 16 | DHT22 (T/UR do ar) | 1 fio | DATA → 16 | Módulo de 3 pinos já tem pull-up. Sensor "nu" de 4 pinos: 10 kΩ DATA↔3V3. |
| 21 / 22 | I2C SDA / SCL | I2C | OLED SSD1306 0x3C | O mesmo barramento recebe SHT31 (0x44) e BH1750 (0x23) nas expansões. |
| 14 | Boia do reservatório | Entrada, pull-up interno | boia entre 14 e GND | **Fechado = água OK.** Aberto ou fio rompido = nível baixo (falha segura). |
| 13 | Botão local | Entrada, pull-up interno | botão entre 13 e GND | Toque curto = próxima tela; 3 s = reconhecer alarme. |
| 25 | PWM da bomba | LEDC ch0, 5 kHz, 10 bits | → 100 Ω → gate do MOSFET Q1 | **10 kΩ gate↔GND** (pull-down externo). |
| 26 | PWM do LED grow | LEDC ch1, 1 kHz, 10 bits | → 100 Ω → gate do MOSFET Q2 | 10 kΩ gate↔GND. |
| 27 | Relé 1 — exaustor | Saída digital | IN1 do módulo de relés | Exaustor no contato **NA**. |
| 33 | Relé 2 — habilitação do LED | Saída digital | IN2 do módulo de relés | LED no contato **NA**, em série com Q2. |
| 17 | Buzzer | Saída digital | → 1 kΩ → base de NPN (BC547) → buzzer 5 V | Buzzer ativo. |
| 2 | LED de status (placa) | Saída | LED azul da placa | *Heartbeat*. |
| 5, 18, 19, 23 | **Reservados** LoRa (VSPI: CS, SCK, MISO, MOSI) | — | RFM95/SX1276 915 MHz | Expansão RX-01. Não usar para outra coisa. |
| 36 (VP), 15 | **Reservados** LoRa DIO0, RST | — | — | GPIO15 é de *strapping*; só pode ir para o RST do rádio. |
| 12 | **NÃO USAR** | — | — | *Strapping* da tensão da flash. Nível alto no boot impede o ESP32 de iniciar. |
| 0, 1, 3 | Boot / UART0 | — | USB-serial | Console e gravação. |

## 2. Alimentação

```
Tomada ── Fonte 12 V ≥ 6 A (fechada, certificada) ── Fusível 7,5 A ──┬── LED grow 12 V (≤ 36 W) via Relé 2 + Q2
                                                                     ├── Exaustor 12 V via Relé 1
                                                                     ├── Buck B1 → 5,0 V ── VIN do ESP32, módulo de relés (JD-VCC), buzzer
                                                                     └── Fusível 1 A ── Buck B2 → 9,0 V ── Bomba via Q1
GND comum: um único ponto estrela no borne de GND da fonte.
```

- **B2 (9 V) é o limite físico da bomba.** Ajuste o B2 com o multímetro **antes** de ligar a bomba e cole uma etiqueta "9,0 V". O PWM só modula abaixo disso. A fonte de 19 V do notebook deixa de alimentar a bomba.
- Orçamento: LED 3 A + exaustor 0,2 A + bomba ~0,5 A (a 9 V) + lógica ~0,3 A (a 5 V) ≈ **4 A em 12 V** → fonte de 6 A dá folga de ~50 %.
- O ESP32 recebe 5 V no **VIN** (nunca 12 V). Gravar pelo USB com a fonte ligada é permitido: o VIN tem diodo na DevKit, mas confirme na sua placa.

## 3. Circuitos de potência

**Q1/Q2 — chave *low-side* com MOSFET *logic-level*** (IRLZ44N, IRLB8721 ou AO3400 em módulo; **não** use IRFZ44N/IRF540, que não conduzem totalmente com 3,3 V no gate):

```
+9 V (B2) ──┬──────────────┐                +12 V ── Relé 2 (NA) ──┐
            │              │                                       │
          Bomba      D1 1N5819 (cátodo no +)                   LED grow 12 V
            │              │                                       │
            └──────┬───────┘                                       │
                 Dreno Q1                                        Dreno Q2
GPIO25 ─ 100 Ω ─ Gate Q1                    GPIO26 ─ 100 Ω ─ Gate Q2
                 Fonte Q1 ─ GND                                  Fonte Q2 ─ GND
           10 kΩ gate ↔ GND                                10 kΩ gate ↔ GND
```

- **D1 (diodo de roda livre)** em antiparalelo com a bomba é obrigatório: sem ele, o pico indutivo destrói o MOSFET.
- O **pull-down de 10 kΩ** mantém a bomba desligada enquanto o ESP32 está em reset/boot, quando o GPIO flutua. Isso é o RNF-01 em hardware.
- **Módulo de relés:** remova o jumper JD-VCC↔VCC e alimente o JD-VCC com 5 V do B1 e o VCC (lado do optoacoplador) com 3,3 V do ESP32. Os módulos comuns são **ativos em nível baixo**: configure `SCCP_RELAY_ACTIVE_LOW=y` no `menuconfig` e confirme que, durante o boot, o relé **não** fecha. Se fechar, adicione um pull-up de 10 kΩ IN↔3V3.

## 4. Mecânica da SCCP Box

Caixa de 40 × 40 × 60 cm (MDF 6 mm pintado ou caixa organizadora opaca). Paredes internas com refletivo (mylar). Compartimento inferior de ~12 cm para o reservatório de 5 L e a bomba, separado por prateleira com furo para a mangueira de 4 mm. Exaustor 80 mm de 12 V no alto da lateral e entrada de ar com tela na parte baixa da lateral oposta. O controlador fica **fora** da caixa (umidade), em gabinete com prensa-cabos. O DHT22 fica na meia altura, longe do jato do exaustor.

## 5. Checklist de liberação (antes de energizar cargas)

- [ ] Saída do B2 medida em 9,0 V ± 0,2 V **sem** a bomba ligada.
- [ ] D1 no sentido certo (cátodo no +9 V).
- [ ] Pull-downs de 10 kΩ nos gates de Q1 e Q2 conferidos com o multímetro.
- [ ] Reset do ESP32 com a bomba "ligada" no firmware: a bomba **para** e não volta durante o boot (vídeo).
- [ ] Relés não fecham durante o reset/boot (vídeo).
- [ ] Fusíveis instalados; GND em estrela; nenhuma emenda exposta.
- [ ] Boia aberta → bomba bloqueada (F01).
- [ ] Fotos frente/verso da montagem em `docs/evidencias/montagem/`.

Assinado por: ________ (montagem) · ________ (revisão) · data: __/__/____
