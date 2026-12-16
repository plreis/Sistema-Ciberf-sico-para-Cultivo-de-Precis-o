#include "sccp_core.h"

#include <math.h>

bool sccp_config_is_valid(const sccp_config_t *config, uint16_t effective_revision)
{
    if (config == NULL) {
        return false;
    }
    if (config->soil_wet_target <= config->soil_dry_threshold ||
        config->fan_off_temp >= config->fan_on_temp ||
        config->fan_off_rh >= config->fan_on_rh ||
        config->dose_s > config->pump_max_on_s ||
        config->pump_max_on_s > 120 ||
        config->pump_duty_auto < 100 ||
        config->pump_duty_auto > 1000 ||
        config->led_dim_max > 1000 ||
        config->absorption_s < 60 ||
        config->absorption_s > 7200 ||
        config->ramp_min > 120 ||
        config->max_daily_pump_s > 1800 ||
        config->light_on_min > 1439 ||
        config->light_off_min > 1439 ||
        config->config_rev_candidate <= effective_revision) {
        return false;
    }
    return true;
}

bool sccp_calibration_is_valid(const sccp_calibration_t *cal)
{
    return cal != NULL && cal->dry_mv <= 3300 &&
           cal->wet_mv <= 3300 && cal->dry_mv != cal->wet_mv &&
           cal->cal_id != 0;
}

bool sccp_average_raw(const int *samples, size_t count, int *average)
{
    if (samples == NULL || average == NULL || count < 16) {
        return false;
    }

    int64_t sum = 0;
    for (size_t i = 0; i < count; ++i) {
        if (samples[i] < 0 || samples[i] > 4095) {
            return false;
        }
        sum += samples[i];
    }

    *average = (int)((sum + (int64_t)(count / 2)) / (int64_t)count);
    return true;
}

int16_t sccp_index_mille_from_mv(uint16_t mv, const sccp_calibration_t *cal)
{
    if (!sccp_calibration_is_valid(cal)) {
        return -1;
    }
    double span = (double)cal->wet_mv - (double)cal->dry_mv;
    if (span == 0.0) {
        return -1;
    }
    double index = ((double)mv - cal->dry_mv) * 1000.0 / span;
    if (index < 0.0) {
        index = 0.0;
    } else if (index > 1000.0) {
        index = 1000.0;
    }
    return (int16_t)lround(index);
}

double sccp_vpd_kpa(double temperature_c, double relative_humidity_pct)
{
    if (!isfinite(temperature_c) || !isfinite(relative_humidity_pct) ||
        relative_humidity_pct < 0.0 || relative_humidity_pct > 100.0) {
        return NAN;
    }
    double saturation_kpa =
        0.6108 * exp(17.27 * temperature_c / (temperature_c + 237.3));
    return saturation_kpa * (1.0 - relative_humidity_pct / 100.0);
}
