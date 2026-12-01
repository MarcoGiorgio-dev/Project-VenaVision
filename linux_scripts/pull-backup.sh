#!/bin/bash
set -euo pipefail

SRC=bkpuser@192.168.1.10
BASE=/srv/backup
DEST=$BASE/server1
LOG=$BASE/pull-backup.log
KEEP=30

mountpoint -q $BASE || { echo 'ERROR: backup disk is not mounted' >&2; exit 1; }

exec >> $LOG 2>&1
echo "=== $(date '+%F %T') start ==="

exec 9>$BASE/.lock
flock -n 9 || { echo 'ERROR: another run is still active'; exit 1; }

STAMP=$(date +%F_%H%M)
NEW=$DEST/$STAMP
LAST=$DEST/latest
[ -d $LAST ] || LAST=
SSH='ssh -o BatchMode=yes -o ConnectTimeout=15'

run_rsync() {
  local rc=0
  rsync "$@" || rc=$?
  if [ $rc -ne 0 ] && [ $rc -ne 24 ]; then
    echo "ERROR: rsync failed with code $rc"
    exit $rc
  fi
}

mkdir -p $DEST
rm -rf $DEST/*.partial
mkdir -p $NEW.partial/app $NEW.partial/project

run_rsync -a --delete -e "$SSH" ${LAST:+--link-dest=$LAST/app} $SRC:/var/backups/app/ $NEW.partial/app/
run_rsync -a --delete --exclude=venv --exclude=__pycache__ --exclude='*.pyc' --exclude=.env -e "$SSH" ${LAST:+--link-dest=$LAST/project} $SRC:/project_venavision/ $NEW.partial/project/

mv $NEW.partial $NEW
ln -sfn $STAMP $DEST/latest

ls -1d $DEST/20* | grep -v partial | head -n -$KEEP | xargs -r rm -rf || true

echo "=== $(date '+%F %T') done: $STAMP ==="
