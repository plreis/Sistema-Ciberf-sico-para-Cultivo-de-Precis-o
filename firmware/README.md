# Firmware SCCP (ESP-IDF v6.1)

**Estado atual (17/12/2026):** RF-01 iniciado: `app_main` desliga GPIO25/27/33 antes de qualquer outra inicialização; a sonda no ADC1_CH6 é lida com média de 16 amostras, convertida para mV via `adc_cali` line fitting e normalizada pela calibração de dois pontos carregada da NVS (`sccp/soil_dry_mv`, `sccp/soil_wet_mv`, `sccp/soil_cal_id`). Sem calibração válida, a qualidade é `SEM_CALIBRACAO`; em falha de aquisição/calibração ADC, a qualidade é `ERRO` e a última amostra numérica é mantida. A amostragem usa período de 1 s. A gravação/atualização da calibração pelo bloco Modbus ainda depende do RF-11.

## Estado resumido dos requisitos de firmware

| Requisitos | Estado no código atual | Bloqueio/validação necessária |
|---|---|---|
| RF-01 | Parcial: ADC do solo, média, calibração NVS e qualidade implementados no código atual. | Build ESP-IDF e ensaio no ESP32 com bancada. |
| RF-02..RF-05 | Não implementados ou ainda não integrados na aplicação atual. | Drivers DS18B20/DHT22/LDR/boia e testes físicos. |
| RF-06..RF-09 | Núcleo contém validações/configuração e VPD, mas controle de atuadores/máquina completa não está integrado neste baseline. | Implementar máquina de estados, intertravamentos, modos e comandos; ensaios F. |
| RF-10 | Saída segura no reset presente no caminho inicial, mas estados BOOT/SELF_TEST/READY/FAULT/MAINTENANCE completos não estão demonstrados aqui. | Integrar transições e validar reset físico. |
| RF-11 | Contrato e simulador existem no repositório; servidor Modbus do ESP32 não está demonstrado nesta aplicação. | Implementar servidor, snapshots mutex, blocos/atomicidade e teste I01 real. |
| RF-12 | Não há integração demonstrada de STA/SNTP neste código. | Credenciais menuconfig/NVS, reconexão e ensaio 5 min sem rede. |
| RF-13 | OLED/botão/buzzer não estão demonstrados no firmware atual. | Implementar IHM e ACK local; teste F05. |
| RF-14 | Leitura NVS da calibração existe; persistência completa de configuração/calibração com versão/CRC ainda precisa ser integrada. | Implementar gravação segura e ensaio de NVS apagada/corrompida. |
| RF-15 | `printf` serial periódico existe em formato ad hoc, não um log CSV fixado demonstrado contra `salvar_serial.py`. | Padronizar cabeçalho e 1 linha/s; importar captura de 10 min. |

Neste ambiente não há `idf.py` nem compilador C disponíveis nesta sessão.
Portanto, não é possível afirmar build ESP-IDF, testes Unity ou comportamento
físico. A validação dos requisitos acima depende do ESP-IDF instalado e da
bancada/ESP32.

Requisitos a implementar: [REQUISITOS §2](../docs/requisitos/REQUISITOS.md#2-firmware-do-esp32--responsável-vitor). Estrutura-alvo (ver Etapa III §6.1):

```
firmware/
  main/                    app_main: estado seguro primeiro, cria tarefas
  components/sccp_core/    lógica pura (estados, intertravamentos, VPD, validação) → testável no host
  components/sccp_drivers/ ADC+cali, 1-Wire, DHT22, LEDC, GPIO, OLED
  components/sccp_modbus/  servidor esp-modbus conforme o mapa v1
  test/                    testes U01..U13 (linux target + Unity)
```

**Build:** clone o repositório em caminho **sem acentos** (`~/sccp`), depois `idf.py set-target esp32 && idf.py build`. As credenciais de Wi-Fi vão no `idf.py menuconfig`, e o `sdkconfig` é ignorado pelo git. Evidência de compilação: `docs/evidencias/compilacao_baseline_repo.txt`.

**Problemas conhecidos da baseline** (já viraram requisitos): retorno de `adc_oneshot_read` ignorado (RF-01/U02); conversão linear 3,3/4095 sem `adc_cali` (RF-01); bomba acionável pelo potenciômetro sem intertravamento nem tempo máximo (RF-06/RF-09); limite de 9 V só por duty cycle numa fonte de 19 V (ADR 0005).
