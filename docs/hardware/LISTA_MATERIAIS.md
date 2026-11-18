# Lista de materiais — protótipo SCCP Box

Preços são **estimativas de referência (nov/2026)** para orçamento. Confirmar no fornecedor antes de comprar e registrar a cotação real na coluna "Pago". A coluna "Status" deve ser atualizada por quem comprar ou conferir o item.

| # | Item | Qtd | Est. unit. (R$) | Status | Pago | Observação |
|---:|---|---:|---:|---|---|---|
| 1 | ESP32 DevKit V1 (30 pinos) | 1 | 45 | já temos | | |
| 2 | Sonda capacitiva de umidade v2.0 | 1 | 15 | já temos | | Conferir se o CI é TLC555 (3,3 V ok) |
| 3 | DS18B20 sonda à prova d'água | 1 | 18 | já temos (professor) | | |
| 4 | Resistor 4,7 kΩ (1-Wire) | 1 | 0,20 | comprar | | |
| 5 | DHT22 / AM2302 em módulo | 1 | 35 | comprar | | Alternativa: SHT31 (≈ R$ 45) |
| 6 | Módulo LDR (fotorresistor) com saída analógica | 1 | 6 | comprar | | |
| 7 | Boia de nível magnética vertical | 1 | 15 | comprar | | Contato NA/NF reversível |
| 8 | Display OLED 0,96" I2C SSD1306 | 1 | 25 | comprar | | |
| 9 | Botão tátil + capa | 1 | 2 | comprar | | |
| 10 | Buzzer ativo 5 V + BC547 + 1 kΩ | 1 | 5 | comprar | | |
| 11 | Potenciômetro 10 kΩ | 1 | 4 | já temos | | |
| 12 | Módulo de relés 2 canais 5 V com optoacoplador | 1 | 18 | já temos | | Verificar o jumper JD-VCC |
| 13 | MOSFET *logic-level* IRLZ44N (ou módulo AO3400) | 2 | 8 | comprar | | Bomba e LED |
| 14 | Diodo Schottky 1N5819 | 2 | 1 | comprar | | Roda livre |
| 15 | Resistores 100 Ω e 10 kΩ | 4 | 0,20 | comprar | | Gate e pull-down |
| 16 | Conversor buck LM2596 (ajustável) | 2 | 12 | comprar | | 5 V lógica; 9 V bomba |
| 17 | Fonte chaveada 12 V 6 A (72 W), fechada | 1 | 70 | comprar | | Com certificação INMETRO |
| 18 | Porta-fusível de lâmina + fusíveis 7,5 A e 1 A | 2 | 6 | comprar | | |
| 19 | Placa perfurada, bornes KF301, conectores JST, fios | 1 | 40 | comprar | | |
| 20 | Gabinete do controlador (patola) + prensa-cabos | 1 | 30 | comprar | | |
| 21 | Minibomba submersível (9–12 V) | 1 | 25 | já temos (9 V) | | Caracterizar vazão (RH-05) |
| 22 | Mangueira 4 mm + gotejador + conexões | 1 | 15 | comprar | | |
| 23 | Reservatório 5 L com tampa | 1 | 20 | comprar | | |
| 24 | Exaustor/cooler 12 V 80 mm | 1 | 20 | comprar | | |
| 25 | LED full spectrum 12 V (≤ 36 W, barra/COB) | 1 | 120 | comprar | | Dimerizável por PWM no negativo |
| 26 | Caixa 40 × 40 × 60 cm (MDF 6 mm ou organizadora opaca) | 1 | 90 | comprar | | |
| 27 | Manta refletiva (mylar) + tela para entrada de ar | 1 | 40 | comprar | | |
| 28 | Vaso 3 L + substrato + sementes de tomate Micro-Tom | 1 | 40 | comprar | | |

**Estimativa total:** ≈ R$ 753. **Já disponível:** ≈ R$ 125 (itens 1, 2, 3, 11, 12, 21). **A comprar:** ≈ R$ 628.

O custo de produto em lote (usado no plano de negócios) é diferente do custo deste protótipo, porque usa módulo ESP32 soldado em PCB própria e compra em volume. Ver `entregas/etapa_iv`.
