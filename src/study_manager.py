import json
from datetime import timedelta
from pathlib import Path

from study_task import StudyTask


class StudyManager:
    def __init__(self):
        self.tasks = []

    def find_task(self, task_id):
        for task in self.tasks:
            if task.task_id == task_id:
                return task
        return None

    def add_task(self, task):
        if self.find_task(task.task_id) is not None:
            raise ValueError("This ID already exists.")
        self.tasks.append(task)

    def remove_task(self, task_id):
        task = self.find_task(task_id)
        if task is None:
            raise ValueError("Task not found.")
        self.tasks.remove(task)

    def record_study(self, task_id, minutes):
        task = self.find_task(task_id)
        if task is None:
            raise ValueError("Task not found.")
        if type(minutes) is not int or not 1 <= minutes <= task.remaining():
            raise ValueError(f"Remaining time is {task.remaining()} min. Check your entry.")
        task.studied += minutes

    def ordered_tasks(self):
        # An earlier exam comes first. Equal dates use priority, then entry order.
        ordered = []
        for task in self.tasks:
            position = len(ordered)
            while position > 0:
                previous = ordered[position - 1]
                if (previous.exam_date, previous.priority) <= (task.exam_date, task.priority):
                    break
                position -= 1
            ordered.insert(position, task)
        return ordered

    def create_plan(self, today, daily_minutes):
        if type(daily_minutes) is not int or not 1 <= daily_minutes <= 1440:
            raise ValueError("Daily minutes must be between 1 and 1440.")

        sessions = []
        shortages = []
        day = today
        available = daily_minutes
        for task in self.ordered_tasks():
            remaining = task.remaining()
            # Study stops before the exam day. Never mark planned work as done.
            while remaining > 0 and task.days_left(day) > 0:
                minutes = min(remaining, available)
                sessions.append((day, task, minutes))
                remaining -= minutes
                available -= minutes
                if available == 0:
                    day += timedelta(days=1)
                    available = daily_minutes
            if remaining > 0:
                shortages.append((task, remaining))
        return sessions, shortages

    def statistics(self):
        completed = studied = total = 0
        for task in self.tasks:
            if task.remaining() == 0:
                completed += 1
            studied += task.studied
            total += task.minutes
        return completed, studied, total

    def save(self, filename):
        path = Path(filename)
        temporary = path.with_suffix(".tmp")
        data = [vars(task) for task in self.tasks]
        temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(path)

    def load(self, filename):
        path = Path(filename)
        if not path.exists():
            return
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("Expected a list of tasks.")
        restored = StudyManager()
        for record in data:
            restored.add_task(StudyTask(**record))
        self.tasks = restored.tasks
