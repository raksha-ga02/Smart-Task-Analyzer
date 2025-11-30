from django.test import TestCase
from datetime import date, timedelta
from .scoring import compute_task_score, detect_cycles, CircularDependencyError

class ScoringAlgorithmTests(TestCase):

    def setUp(self):
        today = date.today()
        self.tasks = {
            1: {
                "id": 1,
                "title": "Task A",
                "due_date": (today + timedelta(days=2)).isoformat(),
                "estimated_hours": 2,
                "importance": 5,
                "dependencies": []
            },
            2: {
                "id": 2,
                "title": "Task B",
                "due_date": (today + timedelta(days=5)).isoformat(),
                "estimated_hours": 4,
                "importance": 8,
                "dependencies": [1]
            }
        }

    def test_score_calculation(self):
        score, explanation = compute_task_score(self.tasks[1], self.tasks, "smart_balance")
        self.assertTrue(score > 0)

    def test_dependency_impact(self):
        task1_score, _ = compute_task_score(self.tasks[1], self.tasks, "smart_balance")
        task2_score, _ = compute_task_score(self.tasks[2], self.tasks, "smart_balance")
        self.assertTrue(task2_score >= task1_score)

    def test_circular_dependency(self):
        circular_tasks = {
            1: {"id": 1, "dependencies": [2]},
            2: {"id": 2, "dependencies": [1]},
        }
        with self.assertRaises(CircularDependencyError):
            detect_cycles(circular_tasks)
