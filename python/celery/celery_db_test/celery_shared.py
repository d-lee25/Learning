from celery import Celery, shared_task
import time


@shared_task
def shared_task_test():
    """Return the sum of x and y."""
    print("Starting shared task")
    
    time.sleep(3)

    return "This is task 2 result completed"