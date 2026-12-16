# Firmware SCCP (ESP-IDF v6.1)

**Estado atual (16/12/2026):** RF-01 iniciado: `app_main` desliga GPIO25/27/33 antes de qualquer outra inicialização; a sonda no ADC1_CH6 é lida com média de 16 amostras, convertida para mV via `adc_cali` line fitting e normalizada pela calibração de dois pontos carregada da NVS (`sccp/soil_dry_mv`, `sccp/soil_wet_mv`, `sccp/soil_cal_id`). Sem calibração válida, a qualidade é `SEM_CALIBRACAO`; em falha de aquisição/calibração ADC, a qualidade é `ERRO` e a última amostra numérica é mantida. A amostragem usa período de 1 s. A gravação/atualização da calibração pelo bloco Modbus ainda depende do RF-11.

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
