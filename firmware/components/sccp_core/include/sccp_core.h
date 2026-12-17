#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef enum {
    SCCP_QUALITY_AUSENTE = 0,
    SCCP_QUALITY_VALIDA = 1,
    SCCP_QUALITY_ERRO = 2,
    SCCP_QUALITY_OBSOLETA = 3,
    SCCP_QUALITY_SEM_CALIBRACAO = 4,
} sccp_quality_t;

typedef struct {
    uint16_t soil_dry_threshold;
    uint16_t soil_wet_target;
    uint16_t dose_s;
    uint16_t absorption_s;
    uint16_t pump_max_on_s;
    uint16_t pump_duty_auto;
    int16_t fan_on_temp;
    int16_t fan_off_temp;
    uint16_t fan_on_rh;
    uint16_t fan_off_rh;
    uint16_t light_on_min;
    uint16_t light_off_min;
    uint16_t led_dim_max;
    uint16_t ramp_min;
    uint16_t max_daily_pump_s;
    uint16_t config_rev_candidate;
} sccp_config_t;

typedef struct {
    uint16_t dry_mv;
    uint16_t wet_mv;
    uint16_t light_threshold;
    uint16_t cal_id;
} sccp_calibration_t;

bool sccp_config_is_valid(const sccp_config_t *config, uint16_t effective_revision);
bool sccp_average_raw(const int *samples, size_t count, int *average);
int16_t sccp_index_mille_from_mv(uint16_t mv, const sccp_calibration_t *cal);
double sccp_vpd_kpa(double temperature_c, double relative_humidity_pct);
bool sccp_calibration_is_valid(const sccp_calibration_t *cal);

#ifdef __cplusplus
}
#endif
