#!/bin/bash
# start.sh - Script to start the Celery worker

# Activate your virtual environment if needed
# source /path/to/venv/bin/activate

# Start the Celery worker with the app module 'myapp'
celery -A celery_1 worker  --loglevel=info &
celery -A celery_2 worker  --loglevel=info