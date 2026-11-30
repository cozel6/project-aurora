#!/usr/bin/env bash
# scripts/sync_to_pi.sh - impinge proiectul PC -> Pi peste reteaua izolata (FARA internet).
# Ruleaza pe PC in Git Bash:  bash scripts/sync_to_pi.sh cozel@192.168.50.10
#
# Transfer = tar + scp (rsync NU e necesar pe niciuna din masini).
# Exclude .venv si config/lab.yaml => extragerea peste repo-ul existent de pe Pi
# PASTREAZA venv-ul (nereconstruibil offline) si configul masinii. Nu sterge fisiere
# care au fost ulterior sterse pe PC (tar doar adauga/suprascrie).
set -euo pipefail

DEST="${1:?Usage: bash scripts/sync_to_pi.sh user@pi_ip}"
SRC="$(cd "$(dirname "$0")/.." && pwd)"        # radacina repo (scripts/..)
TARBALL="/tmp/aurora_sync.tgz"

echo ">> Construiesc arhiva din: $SRC"
tar czf "$TARBALL" -C "$SRC" \
    --exclude='.git' \
    --exclude='.venv' \
    --exclude='plugins' \
    --exclude='.claude' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='*.sync-conflict-*' \
    --exclude='config/lab.yaml' \
    --exclude='data/datasets/*' \
    --exclude='data/pcap/*' \
    --exclude='data/logs/*' \
    --exclude='ml/models/*.joblib' \
    .

SIZE="$(du -h "$TARBALL" | cut -f1)"
echo ">> Arhiva: $TARBALL ($SIZE)"

echo ">> Copiez pe $DEST:/tmp/ ..."
scp "$TARBALL" "$DEST:/tmp/aurora_sync.tgz"

echo ""
echo ">> Gata. ACUM, pe Pi (SSH), extrage PESTE repo-ul existent (pune calea ta reala):"
echo "     tar xzf /tmp/aurora_sync.tgz -C ~/project-aurora"
echo ""
echo "   .venv si config/lab.yaml raman neatinse (nu sunt in arhiva)."
