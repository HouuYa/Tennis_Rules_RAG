#!/usr/bin/env bash
set -euo pipefail

SQL_FILE="supabase_setup.sql"

if [ ! -f "$SQL_FILE" ]; then
  echo "ERROR: $SQL_FILE not found in project root." >&2
  exit 1
fi

# Prefer psql if DATABASE_URL is set
if command -v psql >/dev/null 2>&1; then
  if [ -z "${DATABASE_URL:-}" ]; then
    echo "DATABASE_URL is not set. To run automatically, set it first, e.g.:"
    echo "  export DATABASE_URL='postgresql://postgres:password@host:5432/postgres'"
    echo "Or run the SQL manually in Supabase SQL Editor (Dashboard → SQL Editor → Run)."
    exit 1
  fi
  echo "Applying $SQL_FILE to $DATABASE_URL using psql..."
  psql "$DATABASE_URL" -f "$SQL_FILE"
  echo "Done."
  exit 0
fi

# If psql not available, fall back to supabase CLI guidance
if command -v supabase >/dev/null 2>&1; then
  echo "psql not found but supabase CLI is available. You can run the SQL via an interactive DB session:"
  echo "  supabase db connect"
  echo "Then, in the opened psql prompt, run: \i $SQL_FILE"
  echo "Alternatively, paste the SQL into Supabase Dashboard → SQL Editor and run it there."
  exit 0
fi

echo "Neither psql nor the supabase CLI is installed. Please install one and retry, or run the SQL manually in Supabase SQL Editor." >&2
exit 1
