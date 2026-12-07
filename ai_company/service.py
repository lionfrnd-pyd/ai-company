from .store import TaskError


def execute(store, task_id, runner):
    store.start(task_id)
    try:
        task = store.get(task_id)
        report = runner(store.context(task_id), bool(task["research"]))
        store.submit(task_id, report)
        return report
    except KeyboardInterrupt:
        store.fail(task_id, "Interrupted")
        raise
    except Exception as exc:
        store.fail(task_id, type(exc).__name__)
        raise TaskError(f"업무 #{task_id} 실행 실패: {type(exc).__name__}") from None
