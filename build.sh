#!/usr/bin/env bash
# Build do Render: instala dependências, junta os estáticos e aplica as migrations.
# Rodar sempre a partir da raiz do repositório (é o que o Render faz).
set -o errexit

pip install -r requirements.txt

cd src
python manage.py collectstatic --no-input
python manage.py migrate --no-input

# --- Opcionais (o plano gratuito do Render não tem Shell, então vão por variável) ---
# POPULAR_DADOS=true  -> carrega as contas/pets de demonstração (só se ainda não existirem)
if [ "${POPULAR_DADOS:-false}" = "true" ]; then
  python manage.py popular_dados
fi

# Cria o superusuário do /admin se DJANGO_SUPERUSER_EMAIL e DJANGO_SUPERUSER_PASSWORD existirem.
# Se ele já existe, o comando só avisa e o build continua.
if [ -n "${DJANGO_SUPERUSER_EMAIL:-}" ] && [ -n "${DJANGO_SUPERUSER_PASSWORD:-}" ]; then
  DJANGO_SUPERUSER_NOME="${DJANGO_SUPERUSER_NOME:-Administrador}" \
    python manage.py createsuperuser --no-input || echo "Superusuário já existe, seguindo."
fi
