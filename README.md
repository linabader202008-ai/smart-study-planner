# Smart Study Planner

A Python console app that turns exam dates, task priorities and available study time into a daily plan. If the work cannot fit before an exam, the planner shows exactly how many minutes are still unscheduled.

## Try it

Run the example from the project folder with Python 3.10 or newer. It uses the standard library and leaves your saved tasks untouched.

```sh
python src/main.py --demo
```

To start your own plan, run `python src/main.py`. Add a task with **1**, record time you actually studied with **5**, then choose **6** and enter your available minutes per day. Choose **7** to check progress.

## A three-day example

You have one hour per day starting January 10. You already spent 30 minutes on a 90-minute Java task. Math and Java share an exam date, so the higher-priority Math task goes first.

| Study day | Task | Exam | Priority | Scheduled |
| --- | --- | --- | --- | ---: |
| Jan 10 | Math · Solve equations | Jan 12 | High | 60 min |
| Jan 11 | Java · Review trees | Jan 12 | Medium | 60 min |
| Jan 12 | Python · Practice loops | Jan 13 | Low | 60 min |

**30 of 210 minutes completed (14.3%).** Planning the remaining 180 minutes does not mark them as studied.

If you only have 40 minutes per day, the planner flags 40 minutes of Java and 20 minutes of Python that cannot fit.

## Scheduling rules

1. Order tasks by the nearest exam. Break ties by priority, then keep entry order.
2. Subtract recorded study time and split the remaining work across available days.
3. Stop each task before its exam date. Any unused time on a day can go to the next task.

The daily budget applies to every calendar day starting today. Enter the time still available to you. The planner uses fixed rules and does not track study sessions by clock time.

## Inside the project

- [StudyTask](src/study_task.py) validates a task and calculates days and minutes left.
- [StudyManager](src/study_manager.py) handles ID lookup, insertion sort, scheduling, progress and JSON storage.
- [Main menu](src/main.py) handles input, exam countdowns, task removal and the demo.

Changes are saved locally in `study_data.json`. The data file and its temporary copy are excluded from Git. Removing a task also removes its progress from the totals.

| Operation | Time | Why |
| --- | --- | --- |
| Find, add or remove a task | O(n) | Scan IDs or shift list entries |
| Calculate progress | O(n) | Visit every task once |
| Sort tasks | O(n²) worst case | Insert each task into its ordered position |
| Generate the plan | O(n² + s) worst case | Sort n tasks and create s sessions |

A plan uses O(n + s) additional space for ordered tasks, sessions and shortages.

## Tests

Run `python src/test_planner.py` to check priorities, shared days, shortages, exam-day limits, validation, completion and file recovery.
