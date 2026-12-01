#!/usr/bin/env bash
set -euo pipefail

DB_HOST="localhost"
DB_PORT="5432"
DB_NAME="venavision"
DB_USER="venavision_user"
TABLE_NAME="patients"

ALLOWED_COLUMNS=(first_name last_name birth_date diagnose last_prick blood_type sex follow_up cpr_number notes)

if [[ $# -ne 2 ]]; then
    echo "How to use: ./search_patients.sh <name of column> <value to search for>" >&2
    echo "Available columns: $ALLOWED_COLUMNS"
    exit 1
fi

column="$1"
value="$2"

case "$column" in
    sex|blood_type)
        pattern="$value" ;;
    first_name|last_name|birth_date|diagnose|last_prick|follow_up|cpr_number|notes)
        pattern="%$value%" ;;
    *)
        echo "Unknown column: $column"
        exit 1 ;;
esac

psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -v ON_ERROR_STOP=1 -v v="$pattern" \
    <<< "SELECT * FROM $TABLE_NAME WHERE $column::text ILIKE :'v' ORDER BY $column ASC;"
