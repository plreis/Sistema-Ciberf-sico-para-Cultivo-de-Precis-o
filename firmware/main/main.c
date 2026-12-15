#include "sccp_core.h"

#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

#include "driver/gpio.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "nvs_flash.h"

#define TAG "SCCP"
#define BOMBA_GPIO GPIO_NUM_25
#define EXAUSTOR_GPIO GPIO_NUM_27
#define LUZ_GPIO GPIO_NUM_33
#define SENSOR_GPIO GPIO_NUM_34
#define ADC_CHANNEL ADC_CHANNEL_6
#define BOIA_GPIO GPIO_NUM_14

static adc_oneshot_unit_handle_t adc_handle;
static adc_cali_handle_t adc_cali_handle;

static void set_all_outputs_safe(void)
{
    gpio_config_t config = {
        .pin_bit_mask = (1ULL << BOMBA_GPIO) | (1ULL << EXAUSTOR_GPIO) |
                        (1ULL << LUZ_GPIO),
        .mode = GPIO_MODE_OUTPUT,
        .pull_up_en = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_ENABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    ESP_ERROR_CHECK(gpio_config(&config));
    gpio_set_level(BOMBA_GPIO, 0);
    gpio_set_level(EXAUSTOR_GPIO, 0);
    gpio_set_level(LUZ_GPIO, 0);
}

static void init_adc(void)
{
    adc_oneshot_unit_init_cfg_t unit_config = {.unit_id = ADC_UNIT_1};
    ESP_ERROR_CHECK(adc_oneshot_new_unit(&unit_config, &adc_handle));

    adc_oneshot_chan_cfg_t channel_config = {
        .atten = ADC_ATTEN_DB_12,
        .bitwidth = ADC_BITWIDTH_12,
    };
    ESP_ERROR_CHECK(adc_oneshot_config_channel(adc_handle, ADC_CHANNEL, &channel_config));

    adc_cali_line_fitting_config_t calibration = {
        .unit_id = ADC_UNIT_1,
        .atten = ADC_ATTEN_DB_12,
        .bitwidth = ADC_BITWIDTH_12,
    };
    if (adc_cali_create_scheme_line_fitting(&calibration, &adc_cali_handle) != ESP_OK) {
        adc_cali_handle = NULL;
        ESP_LOGW(TAG, "ADC sem calibracao de fabrica");
    }
}

static void sensor_task(void *parameters)
{
    (void)parameters;
    uint64_t sequence = 0;
    while (true) {
        int raw = 0;
        int mv = 0;
        sccp_quality_t quality = SCCP_QUALITY_ERRO;
        if (adc_oneshot_read(adc_handle, ADC_CHANNEL, &raw) == ESP_OK) {
            if (adc_cali_handle != NULL &&
                adc_cali_raw_to_voltage(adc_cali_handle, raw, &mv) == ESP_OK) {
                quality = SCCP_QUALITY_SEM_CALIBRACAO;
            }
        }

        sccp_calibration_t calibration = {.dry_mv = 1282, .wet_mv = 3188,
                                          .cal_id = 0, .light_threshold = 0};
        int16_t index = sccp_index_mille_from_mv((uint16_t)(mv > 0 ? mv : 0),
                                                 &calibration);
        if (index < 0) {
            index = 0;
            quality = SCCP_QUALITY_SEM_CALIBRACAO;
        } else {
            quality = SCCP_QUALITY_VALIDA;
        }

        printf("BOOT_ID=0,seq=%llu,soil_raw=%d,soil_mv=%d,soil_index=%d,soil_q=%d,"
               "bomba=0,exaustor=0,luz=0\n",
               (unsigned long long)sequence++, raw, mv, index, (int)quality);
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}

void app_main(void)
{
    set_all_outputs_safe();

    esp_err_t nvs_error = nvs_flash_init();
    if (nvs_error == ESP_ERR_NVS_NO_FREE_PAGES ||
        nvs_error == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_ERROR_CHECK(nvs_flash_erase());
        ESP_ERROR_CHECK(nvs_flash_init());
    }

    gpio_reset_pin(BOIA_GPIO);
    gpio_set_direction(BOIA_GPIO, GPIO_MODE_INPUT);
    gpio_set_pull_mode(BOIA_GPIO, GPIO_PULLUP_ONLY);

    init_adc();
    ESP_LOGI(TAG, "Saidas iniciais seguras; Modbus e Wi-Fi pendem de integracao");
    xTaskCreatePinnedToCore(sensor_task, "sccp_sensors", 4096, NULL, 3, NULL, 1);
}
