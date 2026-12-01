#!/bin/bash
set -euo pipefail
umask 027

OUT=/var/backups/app
PROJECT=/project_venavision/Project-VenaVision
FLASK=$PROJECT/flasksite
DB=venavision
mkdir -p $OUT
STAMP=$(date +%F_%H%M)

sudo -u postgres pg_dump -Fc $DB > $OUT/${DB}_$STAMP.dump
sudo -u postgres pg_dump --schema-only --no-owner $DB > $OUT/${DB}_schema_$STAMP.sql
sudo -u postgres pg_dumpall --globals-only > $OUT/globals_$STAMP.sql

if [ -x $FLASK/venv/bin/pip ]; then
  $FLASK/venv/bin/pip freeze > $OUT/requirements-freeze_$STAMP.txt
fi

find /project_venavision -name venv -prune -o -printf '%u:%g %m %p\n' > $OUT/project-perms_$STAMP.txt

CONFIG_PATHS="$FLASK/.env /etc/postgresql/18/main /etc/nginx /etc/letsencrypt"
UNITS=$(grep -rls -e gunicorn -e flasksite /etc/systemd/system 2>/dev/null || true)
LIST=
for p in $CONFIG_PATHS $UNITS; do
  if [ -e $p ]; then LIST="$LIST $p"; fi
done
tar -czf $OUT/config_$STAMP.tar.gz $LIST

find $OUT -type f -mtime +7 -delete

chgrp -R bkpuser $OUT
chmod -R u=rwX,g=rX,o= $OUT
