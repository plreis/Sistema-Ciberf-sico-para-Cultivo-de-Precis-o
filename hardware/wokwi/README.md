# Diagrama Wokwi — SCCP v1

`diagram.json` reproduz a [PINAGEM v1](../../docs/hardware/PINAGEM.md) para **simular** e para **guiar a montagem**.

| Peça no Wokwi | Representa | GPIO |
|---|---|---|
| `sonda_solo_sim` (potenciômetro) | Sonda capacitiva de substrato (o Wokwi não tem essa sonda) | 34 |
| `pot_manutencao` | Potenciômetro de manutenção | 32 |
| `ldr_luz` | LDR de confirmação de luz | 35 |
| `ds18b20_substrato` + `r_pullup_1wire` (4,7 kΩ) | Temperatura do substrato | 4 |
| `dht22_ar` | Temperatura e UR do ar | 16 |
| `oled_ihm` | OLED SSD1306 0x3C | 21 (SDA) / 22 (SCL) |
| `boia_reservatorio` (chave deslizante) | Boia: posição padrão = água OK (fechado para GND) | 14 |
| `botao_local` (tecla **b**) | Botão de tela/ACK | 13 |
| `buzzer_alarme` | Buzzer | 17 |
| `led_bomba` (azul) | Bomba: **no real, MOSFET + diodo + buck de 9 V** | 25 (PWM) |
| `rele1_exaustor` + `led_exaustor` | Exaustor no contato NA | 27 |
| `rele2_iluminacao` + `led_luz_grow` (roxo) | LED grow: relé habilita, PWM dimeriza | 33 (relé) + 26 (PWM) |

**Simular:** compile `firmware/` (caminho sem acentos!) e, no VS Code com a extensão Wokwi, rode *Wokwi: Select Config File* → `hardware/wokwi/wokwi.toml` e depois *Wokwi: Start Simulator*. Ou crie um projeto ESP32 em wokwi.com e cole o `diagram.json`.

**Diferenças em relação ao real:** as cargas são LEDs. No módulo de relés real, o VCC vai em 3,3 V e o JD-VCC em 5 V, sem o jumper (ver PINAGEM §3). Os módulos reais costumam ser ativos em nível baixo.
