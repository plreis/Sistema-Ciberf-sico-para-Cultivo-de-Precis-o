#!/bin/sh
set -eu

: "${SCCP_MQTT_GATEWAY_PASSWORD:?}"
: "${SCCP_MQTT_DASHBOARD_PASSWORD:?}"
: "${SCCP_MQTT_IA_PASSWORD:?}"
: "${SCCP_MQTT_OPERADOR_PASSWORD:?}"

PASSWD_FILE=/mosquitto/config/passwd
: > "$PASSWD_FILE"
mosquitto_passwd -b "$PASSWD_FILE" gateway "$SCCP_MQTT_GATEWAY_PASSWORD"
mosquitto_passwd -b "$PASSWD_FILE" dashboard "$SCCP_MQTT_DASHBOARD_PASSWORD"
mosquitto_passwd -b "$PASSWD_FILE" ia "$SCCP_MQTT_IA_PASSWORD"
mosquitto_passwd -b "$PASSWD_FILE" operador "$SCCP_MQTT_OPERADOR_PASSWORD"
chown mosquitto:mosquitto "$PASSWD_FILE"
chmod 600 "$PASSWD_FILE"

exec su -s /bin/sh mosquitto -c \
  'exec mosquitto -c /mosquitto/config/mosquitto.conf'
