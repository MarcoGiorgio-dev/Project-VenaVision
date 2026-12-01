#!/bin/bash
set -euo pipefail
umask 027

OUT=/var/backups/app
mkdir -p $OUT
STAMP=$(date +%F_%H%M)

sudo -u postgres pg_dump -Fc appdb > $OUT/appdb_$STAMP.dump
sudo -u postgres pg_dumpall --globals-only > $OUT/globals_$STAMP.sql

find /var/www -printf '%u:%g %m %p\n' > $OUT/www-perms_$STAMP.txt

tar -czf $OUT/config_$STAMP.tar.gz /etc/nginx /etc/myapp

find $OUT -type f -mtime +7 -delete

chgrp -R bkpuser $OUT
chmod -R u=rwX,g=rX,o= $OUT
