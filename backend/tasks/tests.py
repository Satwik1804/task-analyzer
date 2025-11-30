from django.test import TestCase
from datetime import date, timedelta

from .scoring import compute_scores


class ScoringTests(TestCase):
    def test_overdue_ranked_higher_in_deadline_driven(self):
        tasks = [
            {
                "id": "1",
                "title": "Overdue task",
                "due_date": (date.today() - timedelta(days=1)).isoformat(),
                "estimated_hours": 2,
                "importance": 5,
                "dependencies": [],
            },
            {
                "id": "2",
                "title": "Future task",
                "due_date": (date.today() + timedelta(days=5)).isoformat(),
                "estimated_hours": 2,
                "importance": 5,
                "dependencies": [],
            },
        ]
        scored = compute_scores(tasks, strategy="deadline_driven")
        self.assertEqual(scored[0]["title"], "Overdue task")

    def test_high_importance_wins_in_high_impact(self):
        tasks = [
            {
                "id": "1",
                "title": "Less important",
                "due_date": None,
                "estimated_hours": 1,
                "importance": 3,
                "dependencies": [],
            },
            {
                "id": "2",
                "title": "Very important",
                "due_date": None,
                "estimated_hours": 1,
                "importance": 9,
                "dependencies": [],
            },
        ]
        scored = compute_scores(tasks, strategy="high_impact")
        self.assertEqual(scored[0]["title"], "Very important")

    def test_fastest_wins_prefers_low_effort(self):
        tasks = [
            {
                "id": "1",
                "title": "Big task",
                "due_date": None,
                "estimated_hours": 10,
                "importance": 8,
                "dependencies": [],
            },
            {
                "id": "2",
                "title": "Quick task",
                "due_date": None,
                "estimated_hours": 1,
                "importance": 8,
                "dependencies": [],
            },
        ]
        scored = compute_scores(tasks, strategy="fastest_wins")
        self.assertEqual(scored[0]["title"], "Quick task")
