#!/usr/bin/env bash
# =============================================================================
# setup_and_git.sh  –  One-shot setup: install deps, init Git, push to GitHub
#
# Usage:
#   chmod +x setup_and_git.sh
#   ./setup_and_git.sh https://github.com/<your-username>/<your-repo>.git
#
# If you leave out the URL the script will still set up everything locally.
# =============================================================================

set -euo pipefail

REMOTE_URL="${1:-}"          # optional first argument: GitHub HTTPS/SSH URL

echo ""
echo "════════════════════════════════════════════════════════════════════"
echo "  STEP 1 – Install Python dependencies"
echo "════════════════════════════════════════════════════════════════════"
pip install -r requirements.txt

echo ""
echo "════════════════════════════════════════════════════════════════════"
echo "  STEP 2 – Create folder structure"
echo "════════════════════════════════════════════════════════════════════"
mkdir -p data/raw data/processed notebooks sql dashboard reports
for dir in data/raw data/processed notebooks sql dashboard reports; do
    touch "$dir/.gitkeep"
    echo "  [OK] $dir/"
done

echo ""
echo "════════════════════════════════════════════════════════════════════"
echo "  STEP 3 – Initialise Git repo"
echo "════════════════════════════════════════════════════════════════════"
if [ ! -d ".git" ]; then
    git init
    echo "  [OK] git init"
else
    echo "  [SKIP] .git already exists"
fi

# .gitignore
cat > .gitignore << 'EOF'
__pycache__/
*.py[cod]
.env
.venv/
venv/
.ipynb_checkpoints/
*.egg-info/
dist/
build/
.DS_Store
EOF
echo "  [OK] .gitignore written"

echo ""
echo "════════════════════════════════════════════════════════════════════"
echo "  STEP 4 – Day 1 Git commit"
echo "════════════════════════════════════════════════════════════════════"
git add -A
git commit -m "Day 1: Data ingestion complete" || echo "  [WARN] Nothing new to commit"

echo ""
echo "════════════════════════════════════════════════════════════════════"
echo "  STEP 5 – Push to GitHub"
echo "════════════════════════════════════════════════════════════════════"
if [ -n "$REMOTE_URL" ]; then
    if ! git remote | grep -q origin; then
        git remote add origin "$REMOTE_URL"
        echo "  [OK] Remote 'origin' set to $REMOTE_URL"
    fi
    git branch -M main
    git push -u origin main
    echo "  [OK] Pushed to GitHub successfully!"
else
    echo "  [SKIP] No remote URL provided."
    echo ""
    echo "  To push later:"
    echo "      git remote add origin https://github.com/<you>/<repo>.git"
    echo "      git branch -M main"
    echo "      git push -u origin main"
fi

echo ""
echo "════════════════════════════════════════════════════════════════════"
echo "  ALL DONE!"
echo "════════════════════════════════════════════════════════════════════"
echo ""
echo "  Next steps:"
echo "    python data_ingestion.py    # Tasks 1, 3, 6, 7"
echo "    python live_nav_fetch.py    # Tasks 4, 5"
echo ""
