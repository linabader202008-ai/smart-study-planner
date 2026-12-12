import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from study_manager import StudyManager
from study_task import StudyTask


class PlannerTest(unittest.TestCase):
    def setUp(self):
        self.manager = StudyManager()
        self.today = date(2027, 1, 10)
        self.task = StudyTask(1, "Java", "Trees", "2027-01-12", 2, 90)
        self.manager.add_task(self.task)

    def test_priority_and_stable_ties(self):
        for number in (2, 3):
            self.manager.add_task(StudyTask(number, "Math", "Quiz", "2027-01-12", 1, 20))
        self.manager.add_task(StudyTask(4, "Art", "Sketch", "2027-01-11", 3, 10))
        self.assertEqual([t.task_id for t in self.manager.ordered_tasks()], [4, 2, 3, 1])

    def test_shortage_before_exam(self):
        sessions, missing = self.manager.create_plan(self.today, 40)
        self.assertEqual([m for day, task, m in sessions], [40, 40])
        self.assertEqual(missing, [(self.task, 10)])
        self.assertEqual(self.task.studied, 0)

    def test_shared_day(self):
        self.manager.record_study(1, 70)
        self.manager.add_task(StudyTask(2, "Math", "Quiz", "2027-01-13", 1, 60))
        sessions, missing = self.manager.create_plan(self.today, 60)
        self.assertEqual([(day.day, m) for day, t, m in sessions], [(10, 20), (10, 40), (11, 20)])
        self.assertFalse(missing)

    def test_exam_today(self):
        self.assertEqual(self.manager.create_plan(date(2027, 1, 12), 120), ([], [(self.task, 90)]))

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            self.manager.add_task(self.task)
        with self.assertRaises(ValueError):
            self.manager.record_study(1, 91)
        with self.assertRaises(ValueError):
            self.manager.create_plan(self.today, 0)
        with self.assertRaises(ValueError):
            StudyTask(2, "Math", "Quiz", "2027-02-30", 1, 30)

    def test_completion_and_removal(self):
        self.manager.record_study(1, 90)
        self.assertEqual(self.manager.statistics(), (1, 90, 90))
        self.assertEqual(self.manager.create_plan(self.today, 60), ([], []))
        self.manager.remove_task(1)
        self.assertEqual(self.manager.statistics(), (0, 0, 0))

    def test_save_and_restore(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "data.json"
            self.manager.record_study(1, 30)
            self.manager.save(path)
            other = StudyManager()
            other.load(path)
            self.assertEqual(other.find_task(1).remaining(), 60)
            path.write_text("invalid", encoding="utf-8")
            with self.assertRaises(ValueError):
                other.load(path)
            self.assertEqual(other.statistics(), (0, 30, 90))


if __name__ == "__main__":
    unittest.main()
