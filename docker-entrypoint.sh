#!/bin/sh
set -e

echo "Running migrations..."
python src/manage.py migrate --noinput

echo "Running tests..."
python src/manage.py test core.tests --noinput

echo "Starting server..."
python src/manage.py runserver 0.0.0.0:8000