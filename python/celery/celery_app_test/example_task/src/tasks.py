## RabbitMQ
from celery import Celery

app = Celery('tasks', backend='redis://localhost', 
             broker='redis://localhost')

@app.task(name='Addition')
def add(x, y):
    return x+y


@app.task(name='Subtraction')
def sub(x, y):
    return x-y