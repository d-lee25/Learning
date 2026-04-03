from celery import Celery
import time

# Create a Celery instance using Redis as the broker and backend.
app = Celery('myapp', broker='redis://localhost:6379/0', backend='redis://localhost:6379/0')

@app.task
def task_2(args):
    """Return the sum of x and y."""
    print(f"Starting Task 2 with {args}")
    
    time.sleep(3)

    return "This is task 2 result completed"