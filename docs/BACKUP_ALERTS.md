# External backup alerts

Healthchecks.io Hobbyist: one check, Simple schedule, Period 1 day, Grace 6 hours,
email integration enabled. A missing success signal alerts after 30 hours.
Do not manually ping the production check to hide an actual backup failure.

Store its UUID HTTPS ping URL in `/etc/finans-backup-healthcheck.url`, root:root,
mode 600. Treat this address as a secret; never commit it. Install the complete
`scripts/notify-backup.sh` as `/usr/local/sbin/finans-backup-notify`, root:root,
mode 700. Install `scripts/finans-backup-alerts.conf` as
`/etc/systemd/system/finans-backup.service.d/alerts.conf`, root:root, mode 644,
then run `sudo systemctl daemon-reload`.

The existing backup script, service and timer remain unchanged. ExecStopPost
sends success only when SERVICE_RESULT=success and the matching attempt/success
JSON records confirm restore and cloud round-trip verification within one hour.
Other results send failure. A missing/unreadable config or network error cannot
turn the backup itself into a failed backup; journald records a generic warning.
No logs or database contents are uploaded. A hard shutdown cannot send failure;
the external 30-hour missing-ping deadline covers this case. Notifications depend
on Healthchecks and email delivery; they are not a guarantee.

After installation, run a real backup using
`sudo systemctl start finans-backup.service`. Inspect journald for both BACKUP OK
and BACKUP ALERT success. Confirm the check received the ping. Test email delivery
with a separate short-period test check, allowing it to expire, and confirm both
failure and recovery emails. Do not deliberately fail the production backup.

If this ping URL has been exposed, replace the check/URL before relying on it;
someone knowing the URL can spoof monitoring signals, but cannot access backups
using the URL alone. Protect any screenshot containing it or its email form.
