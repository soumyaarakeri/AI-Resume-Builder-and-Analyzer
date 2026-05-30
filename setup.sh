#!/usr/bin/env bash
set -e

echo ""
echo "  ⚡ CareerForge AI — Setup"
echo "  =========================="
echo ""

# ── Python check ─────────────────────────────────────────────────────────
python3 --version 2>/dev/null || { echo "❌ Python 3 required."; exit 1; }

# ── Virtual env ───────────────────────────────────────────────────────────
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi
source venv/bin/activate

# ── Dependencies ─────────────────────────────────────────────────────────
echo "📥 Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

# ── .env ─────────────────────────────────────────────────────────────────
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "📝  Created .env — edit it and add your OPENAI_API_KEY"
fi

# ── Migrations ───────────────────────────────────────────────────────────
echo "🗄️  Running migrations..."
python manage.py makemigrations --no-input 2>/dev/null || true
python manage.py migrate --no-input

# ── Static files ─────────────────────────────────────────────────────────
echo "🎨 Collecting static files..."
python manage.py collectstatic --no-input -v 0

# ── Superuser ────────────────────────────────────────────────────────────
echo ""
echo "👤 Create admin account:"
python manage.py createsuperuser || echo "(skipped)"

echo ""
echo "  ✅ Setup complete!"
echo ""
echo "  🚀 Start server:  python manage.py runserver"
echo "  🌐 App:           http://127.0.0.1:8000/"
echo "  🔑 Admin:         http://127.0.0.1:8000/admin/"
echo ""
