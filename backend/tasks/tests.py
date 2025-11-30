from django.test import TestCase
from datetime import date, timedelta

from .scoring import score_task


class ScoringTests(TestCase):
    def test_higher_importance_gets_higher_score(self):
        today = date.today().isoformat()
        low = {"title": "low", "due_date": today,
               "estimated_hours": 2, "importance": 3, "dependencies": []}
        high = {"title": "high", "due_date": today,
                "estimated_hours": 2, "importance": 8, "dependencies": []}
        low_score = score_task(low, deps_count=0).score
        high_score = score_task(high, deps_count=0).score
        self.assertGreater(high_score, low_score)

    def test_past_due_task_scores_higher(self):
        past = (date.today() - timedelta(days=2)).isoformat()
        future = (date.today() + timedelta(days=5)).isoformat()
        t1 = {"title": "past", "due_date": past,
              "estimated_hours": 2, "importance": 5, "dependencies": []}
        t2 = {"title": "future", "due_date": future,
              "estimated_hours": 2, "importance": 5, "dependencies": []}
        s1 = score_task(t1, deps_count=0).score
        s2 = score_task(t2, deps_count=0).score
        self.assertGreater(s1, s2)

    def test_dependency_increases_score(self):
        today = date.today().isoformat()
        base = {"title": "t", "due_date": today,
                "estimated_hours": 2, "importance": 5, "dependencies": []}
        no_dep = score_task(base, deps_count=0).score
        with_dep = score_task(base, deps_count=3).score
        self.assertGreater(with_dep, no_dep)

