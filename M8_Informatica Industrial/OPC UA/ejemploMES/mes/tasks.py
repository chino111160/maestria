from .celery_app import app, settings
from .runner import run_next


@app.task(name="mes.run_next", ignore_result=True, max_retries=0)
def execute_next():
    return run_next(settings)

