from celery import Celery
import time

# Create a Celery instance using Redis as the broker and backend.
app = Celery('myapp', broker='redis://localhost:6379/0', backend='redis://localhost:6379/0')

@app.task
def task_1():
    """Return the sum of x and y."""
    print("starting task 1")
   
    time.sleep(3)

    return "This is task 1 result completed"