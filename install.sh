#!/bin/bash
# Install script for Claude Code skills
# Usage: ./install.sh [skill-name]  - install one skill
#        ./install.sh --all         - install all skills

set -e

SKILLS_DIR="$HOME/.claude/skills"
REPO_DIR="$(cd "$(dirname "$0")" && pwd)"

install_skill() {
  local skill="$1"
  local src="$REPO_DIR/skills/$skill"
  local dest="$SKILLS_DIR/$skill"

  if [ ! -d "$src" ]; then
    echo "Skill '$skill' not found in this repo."
    return 1
  fi

  mkdir -p "$dest"
  cp -r "$src"/* "$dest"/
  echo "Installed: $skill -> $dest"

  # Skill-specific post-install steps
  if [ "$skill" = "nano-banana" ]; then
    setup_nano_banana "$dest"
  fi
}

setup_nano_banana() {
  local dest="$1"

  # Create headshots folder (user drops their face here)
  mkdir -p "$dest/assets/headshots"

  # Create empty .env if not present (user adds GEMINI_API_KEY here)
  if [ ! -f "$dest/.env" ]; then
    cat > "$dest/.env" <<'EOF'
# Get an API key at https://aistudio.google.com/apikey
GEMINI_API_KEY=
EOF
    echo "Created .env stub at $dest/.env - add your GEMINI_API_KEY"
  fi

  # Set up isolated Python venv with required dependencies
  if [ ! -d "$dest/.venv" ]; then
    echo "Creating Python venv for nano-banana..."
    if ! command -v python3 >/dev/null 2>&1; then
      echo "WARNING: python3 not found. Install Python 3.10+ and rerun ./install.sh nano-banana"
      return 0
    fi
    python3 -m venv "$dest/.venv"
    "$dest/.venv/bin/pip" install --quiet --upgrade pip
    "$dest/.venv/bin/pip" install --quiet google-genai pillow pillow-avif-plugin
    echo "Installed deps into $dest/.venv (google-genai, pillow, pillow-avif-plugin)"
  fi
}

if [ "$1" = "--all" ]; then
  for skill_dir in "$REPO_DIR"/skills/*/; do
    skill=$(basename "$skill_dir")
    install_skill "$skill"
  done
  echo ""
  echo "All skills installed."
elif [ -n "$1" ]; then
  install_skill "$1"
else
  echo "Available skills:"
  for skill_dir in "$REPO_DIR"/skills/*/; do
    echo "  - $(basename "$skill_dir")"
  done
  echo ""
  echo "Usage:"
  echo "  ./install.sh <skill-name>   Install a specific skill"
  echo "  ./install.sh --all          Install all skills"
fi
