#!/usr/bin/env bash
set -e
DB=${1:-school_library}
for f in sql/01_schema.sql sql/02_functions.sql sql/03_triggers.sql \
         sql/04_views.sql sql/05_seed.sql sql/06_search.sql; do
  echo ">> Running $f"
  psql -U postgres -d "$DB" -f "$f"
done
echo "Done."
