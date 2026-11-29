#!/usr/bin/env bash
# Nightly backup of Hermes settings + notes, WITHOUT secrets. Prints nothing on success.
set -uo pipefail
DEST="$HOME/backups"
KEEP=14
MAX_MB=50
mkdir -p "$DEST" && chmod 700 "$DEST"
OUT="$DEST/hermes-$(date +%F).tar.gz"

# --ignore-case makes every exclude below match upper/lower case (e.g. OAuth, TOKEN)
tar -czf "$OUT.tmp" -C "$HOME" \
  --ignore-case --warning=no-file-changed --warning=no-file-ignored \
  --exclude='.hermes/hermes-agent' --exclude='.hermes/installs' --exclude='.hermes/tools' --exclude='.hermes/models_dev_cache.json' --exclude='.hermes/logs' \
  --exclude='.hermes/cache' --exclude='.hermes/.cache' \
  --exclude='__pycache__' --exclude='*.pyc' --exclude='node_modules' --exclude='*.sock' \
  --exclude='.env*' \
  --exclude='*token*' --exclude='*secret*' --exclude='*auth*' --exclude='*cred*' \
  --exclude='*.pem' --exclude='*.key' \
  .hermes notes
rc=$?
# tar exit 1 = "a file changed while being read" (normal for live files); 2+ = real error
if [ "$rc" -gt 1 ]; then
  rm -f "$OUT.tmp"; echo "Backup FAILED: tar exit code $rc"; exit 1
fi

# Safety net: refuse to keep a backup that contains anything secret-looking
leak=$(tar -tzf "$OUT.tmp" | grep -iE '(^|/)\.env|token|secret|auth|cred|\.pem$|\.key$' || true)
if [ -n "$leak" ]; then
  rm -f "$OUT.tmp"; echo "Backup FAILED: secret-looking files found, backup deleted:"; echo "$leak" | head -5; exit 1
fi

mv "$OUT.tmp" "$OUT" && chmod 600 "$OUT"
size_mb=$(( $(stat -c %s "$OUT") / 1024 / 1024 ))
if [ "$size_mb" -gt "$MAX_MB" ]; then
  echo "Backup warning: $OUT is ${size_mb} MB (limit ${MAX_MB} MB). Check what grew."
fi

# Keep only the newest $KEEP backups
ls -1t "$DEST"/hermes-*.tar.gz 2>/dev/null | tail -n +$((KEEP + 1)) | xargs -r rm -f --
exit 0
