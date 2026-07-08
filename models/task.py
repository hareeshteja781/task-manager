class Task:
    def __init__(self, task_id=None, user_id=None, title=None, description=None, priority='Medium', status='Pending', due_date=None, created_at=None, updated_at=None):
        self.task_id = task_id
        self.user_id = user_id
        self.title = title
        self.description = description
        self.priority = priority
        self.status = status
        self.due_date = due_date
        self.created_at = created_at
        self.updated_at = updated_at
