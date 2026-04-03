FROM python3.11
ENV db_connection_string="sqlite+aiosqlite:///database.db"
ENV celery_borker_url="redis://localhost:6397/0"
ENV celery_backend_url="redis://localhost:6397/0"
COPY requirements.tx /requirements.txt

RUN pip install -r requirements.txt

WORKDIR /usr/src/app

CMD celery -A app worker --loglevel=info