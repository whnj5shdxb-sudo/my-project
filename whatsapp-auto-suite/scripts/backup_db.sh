#!/bin/sh
set -e
TS=$(date +%Y%m%d)
mkdir -p /backups
pg_dump -U myuser -h db -F c whatsapp_suite > /backups/db_backup_${TS}.sql
