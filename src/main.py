import sys
from datetime import date
from pathlib import Path

from study_manager import StudyManager
from study_task import StudyTask


DATA_FILE = Path(__file__).resolve().parent.parent / "study_data.json"


def read_number(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Please enter a whole number.")


def display_task(task, today):
    if task is None:
        print("Task not found.")
        return
    days = task.days_left(today)
    if days < 0:
        countdown = "Exam passed"
    elif days == 0:
        countdown = "Exam today"
    else:
        countdown = f"{days} day(s) left"
    status = "Done" if task.remaining() == 0 else f"{task.remaining()} min left"
    print(f"{task} | {countdown} | {status}")


def display_plan(manager, today, daily_minutes):
    sessions, shortages = manager.create_plan(today, daily_minutes)
    if not sessions and not shortages:
        print("No unfinished tasks.")
    previous_day = None
    for day, task, minutes in sessions:
        if day != previous_day:
            print(f"\n{day:%a %Y-%m-%d}")
            previous_day = day
        print(f"  {minutes:>3} min  {task.subject} - {task.title}")
    for task, minutes in shortages:
        print(f"Unscheduled: #{task.task_id} {task.title} ({minutes} min)")


def display_statistics(manager):
    completed, studied, total = manager.statistics()
    percent = 100 * studied / total if total else 0
    print(f"Completed tasks: {completed}/{len(manager.tasks)}")
    print(f"Study time: {studied}/{total} min ({percent:.1f}%)")
    print(f"Remaining: {total - studied} min")


def demo():
    manager = StudyManager()
    manager.add_task(StudyTask(1, "Java", "Review trees", "2027-01-12", 2, 90))
    manager.add_task(StudyTask(2, "Math", "Solve equations", "2027-01-12", 1, 60))
    manager.add_task(StudyTask(3, "Python", "Practice loops", "2027-01-13", 3, 60))
    manager.record_study(1, 30)
    print("Sample plan | 60 minutes per day")
    display_plan(manager, date(2027, 1, 10), 60)
    display_statistics(manager)


def main():
    manager = StudyManager()
    try:
        manager.load(DATA_FILE)
    except (OSError, ValueError, TypeError) as error:
        print("Cannot load saved tasks. The file was left unchanged.", error)
        return

    while True:
        print("\n===== SMART STUDY PLANNER =====")
        print("1. Add task             2. Display tasks")
        print("3. Search by ID         4. Remove task")
        print("5. Record study time    6. Create study plan")
        print("7. Show statistics      0. Exit")
        choice = read_number("Choose a number: ")
        today = date.today()
        try:
            if choice == 0:
                print("Goodbye!")
                return
            if choice == 1:
                task = StudyTask(read_number("Task ID: "), input("Subject: "),
                                 input("Task name: "), input("Exam date (YYYY-MM-DD): ").strip(),
                                 read_number("1 High, 2 Medium, 3 Low: "),
                                 read_number("Estimated minutes: "))
                if task.days_left(today) < 1:
                    raise ValueError("Choose a future exam date.")
                manager.add_task(task)
            elif choice == 2:
                if not manager.tasks:
                    print("No tasks yet.")
                for task in manager.ordered_tasks():
                    display_task(task, today)
            elif choice == 3:
                display_task(manager.find_task(read_number("Task ID: ")), today)
            elif choice == 4:
                task_id = read_number("Task ID: ")
                if input("Remove this task and its progress? (y/n): ").lower() != "y":
                    continue
                manager.remove_task(task_id)
            elif choice == 5:
                manager.record_study(read_number("Task ID: "), read_number("Minutes studied: "))
            elif choice == 6:
                display_plan(manager, today, read_number("Available minutes per day from now: "))
            elif choice == 7:
                display_statistics(manager)
            else:
                print("Please select a number from 0 to 7.")
            if choice in (1, 4, 5):
                manager.save(DATA_FILE)
                print("Changes saved.")
        except ValueError as error:
            print(error)
        except OSError as error:
            print("Changes are in memory only. Could not save:", error)


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--demo"]:
            demo()
        else:
            main()
    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye!")
