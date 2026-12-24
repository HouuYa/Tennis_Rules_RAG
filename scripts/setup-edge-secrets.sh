#!/usr/bin/env bash
set -euo pipefail

# Usage:
#   source .env.local && ./scripts/setup-edge-secrets.sh
#   OR
#   ./scripts/setup-edge-secrets.sh "your-gemini-api-key"

KEY="${1:-}" 

if [ -z "$KEY" ]; then
  # Try to load from .env.local, then .env
  ENV_FILE=".env.local"
  [ -f "$ENV_FILE" ] || ENV_FILE=".env"
  if [ -f "$ENV_FILE" ]; then
    # shellcheck disable=SC1091
    set -o allexport; source "./$ENV_FILE"; set +o allexport
    KEY="${GEMINI_API_KEY:-}"
  fi
fi

if [ -z "$KEY" ]; then
  echo "ERROR: GEMINI API key not provided. Pass as first arg or set GEMINI_API_KEY in .env.local" >&2
  exit 1
fi

if ! command -v supabase >/dev/null 2>&1; then
  echo "ERROR: supabase CLI not found. Install it first (https://supabase.com/docs/guides/cli)." >&2
  exit 1
fi

# Set secret
echo "Setting GEMINI_API_KEY secret in Supabase project..."
supabase secrets set GEMINI_API_KEY="$KEY"

echo "Done. Verify in Supabase Dashboard -> Settings -> API Secrets or 'supabase secrets list'"
