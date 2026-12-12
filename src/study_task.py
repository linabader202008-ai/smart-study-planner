from datetime import date


class StudyTask:
    def __init__(self, task_id, subject, title, exam_date, priority, minutes, studied=0):
        for value in (task_id, priority, minutes, studied):
            if type(value) is not int:
                raise ValueError("Expected whole numbers.")
        if task_id < 1 or priority not in (1, 2, 3):
            raise ValueError("Use a positive ID and priority 1, 2 or 3.")
        if minutes < 1 or not 0 <= studied <= minutes:
            raise ValueError("Invalid study time.")
        for text in (subject, title):
            if not isinstance(text, str) or not text.strip():
                raise ValueError("Subject and task name are required.")

        self.task_id = task_id
        self.subject = subject.strip()
        self.title = title.strip()
        self.exam_date = date.fromisoformat(exam_date).isoformat()
        self.priority = priority
        self.minutes = minutes
        self.studied = studied

    def days_left(self, today):
        return (date.fromisoformat(self.exam_date) - today).days

    def remaining(self):
        return self.minutes - self.studied

    def __str__(self):
        level = ("High", "Medium", "Low")[self.priority - 1]
        return (f"#{self.task_id} {self.subject} - {self.title} | {level} | "
                f"{self.studied}/{self.minutes} min | Exam {self.exam_date}")
