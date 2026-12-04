#!/usr/bin/env bash
# Called by systemd ExecStopPost; never print the private ping URL or send logs.
set -Eeuo pipefail
umask 077

protected_file() {
    [[ -f $1 && ! -L $1 && $(stat -c %u "$1") == 0 && $(stat -c %a "$1") == 600 ]]
}
[[ $EUID == 0 ]] || exit 1
config=${FINANS_BACKUP_CONFIG:-/etc/finans-backup.conf}
url_file=/etc/finans-backup-healthcheck.url
protected_file "$config" && protected_file "$url_file" || { echo 'BACKUP ALERT: protected configuration missing.' >&2; exit 1; }
source "$config"
: "${BACKUP_ROOT:?}"
ping_url=$(<"$url_file")
[[ $ping_url =~ ^https://hc-ping\.com/[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$ ]] || { echo 'BACKUP ALERT: invalid ping address.' >&2; exit 1; }

signal=fail
# A successful unit alone is insufficient: require this run's verified result.
if [[ ${SERVICE_RESULT:-} == success && -f $BACKUP_ROOT/last-success.json && -f $BACKUP_ROOT/last-attempt.json ]] &&
   cmp -s "$BACKUP_ROOT/last-success.json" "$BACKUP_ROOT/last-attempt.json" &&
   jq -e '.success == true and .restore_verified == true and .cloud_round_trip_verified == true' "$BACKUP_ROOT/last-success.json" >/dev/null; then
    stamp=$(jq -er '.last_attempt_utc' "$BACKUP_ROOT/last-success.json")
    if epoch=$(date -u -d "$stamp" +%s 2>/dev/null); then
        age=$(( $(date -u +%s) - epoch ))
        if (( age >= 0 && age <= 3600 )); then signal=success; fi
    fi
fi
if [[ $signal == fail ]]; then ping_url+=/fail; fi
# Supply the secret via stdin rather than command arguments; no redirects,
# response body, verbose errors, credentials, database contents or logs sent.
if printf 'url = "%s"\n' "$ping_url" | curl -q --config - --silent --fail --output /dev/null --proto '=https' --connect-timeout 5 --max-time 10 --retry 2 --retry-delay 1 --retry-max-time 25; then
    echo "BACKUP ALERT: $signal signal delivered."
else
    echo 'BACKUP ALERT: signal delivery failed; check external monitoring.' >&2
    exit 1
fi
