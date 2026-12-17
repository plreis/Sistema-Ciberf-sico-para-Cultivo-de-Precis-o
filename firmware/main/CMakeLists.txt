idf_component_register(
    SRCS main.c
    INCLUDE_DIRS "."
    PRIV_REQUIRES esp_adc esp_adc_cal esp_driver_gpio esp_driver_ledc esp_timer nvs_flash sccp_core
)
