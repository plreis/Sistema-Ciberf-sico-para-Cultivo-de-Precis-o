#include <stdio.h>
#include <stdint.h>
#include <unistd.h>

#include "esp_adc/adc_oneshot.h"
#include "esp_err.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

// ESP32 DevKit V1: GPIO34 corresponde ao canal 6 do ADC1.
#define SENSOR_ADC_CHANNEL ADC_CHANNEL_6
#define NUM_AMOSTRAS 32

void app_main(void)
{
    adc_oneshot_unit_handle_t adc_handle;
    const adc_oneshot_unit_init_cfg_t unit_config = {
        .unit_id = ADC_UNIT_1,
    };
    ESP_ERROR_CHECK(adc_oneshot_new_unit(&unit_config, &adc_handle));

    const adc_oneshot_chan_cfg_t channel_config = {
        .atten = ADC_ATTEN_DB_12,
        .bitwidth = ADC_BITWIDTH_12,
    };
    ESP_ERROR_CHECK(adc_oneshot_config_channel(adc_handle,
                                            SENSOR_ADC_CHANNEL,
                                            &channel_config));

    // A velocidade serial e configurada no console do ESP-IDF (115200 baud).
    vTaskDelay(pdMS_TO_TICKS(1000));
    printf("===========================================\n");
    printf(" BANCADA DE CALIBRACAO - SENSOR UMIDADE \n");
    printf("===========================================\n");
    printf("32 amostras por leitura, com pausa de 1 segundo...\n");

    while (1) {
        uint32_t soma_adc = 0;
        for (int i = 0; i < NUM_AMOSTRAS; ++i) {
            int adc_bruto;
            ESP_ERROR_CHECK(adc_oneshot_read(adc_handle,
                                            SENSOR_ADC_CHANNEL, &adc_bruto));
            soma_adc += (uint32_t)adc_bruto;
            usleep(5000);
        }

        const uint16_t adc_medio = soma_adc / NUM_AMOSTRAS;
        // Estimativa solicitada; nao representa uma medicao calibrada do ADC.
        const float tensao_v = (adc_medio * 3.3f) / 4095.0f;
        printf("ADC Bruto: %u | Tensao: %.3f V\n",
               (unsigned)adc_medio, (double)tensao_v);
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
