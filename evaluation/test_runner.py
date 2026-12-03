"""Runner resilience checks with a fake clock; no paid API calls."""
import unittest
from run import PacedGemini

class PacingTests(unittest.TestCase):
    def setUp(self):
        self.now = 0
    def sleep(self, seconds):
        self.now += seconds
    def runner(self, call, retries=3):
        return PacedGemini(call=call, retries=retries, clock=lambda: self.now, sleep=self.sleep)
    def test_spaces_consecutive_calls(self):
        starts = []
        runner = self.runner(lambda: starts.append(self.now))
        for _ in range(3): runner()
        self.assertEqual(starts, [0, 6, 12])
    def test_retries_rate_limit_without_changing_arguments(self):
        attempts = []
        def call(value):
            attempts.append((self.now, value))
            if len(attempts) < 3:
                raise RuntimeError('Gemini quota or rate limit reached.')
            return value
        runner = self.runner(call)
        self.assertEqual(runner('same conversation'), 'same conversation')
        self.assertEqual(attempts, [(0, 'same conversation'), (60, 'same conversation'), (120, 'same conversation')])
    def test_retries_are_bounded(self):
        def call(): raise RuntimeError('Gemini quota or rate limit reached.')
        runner = self.runner(call, retries=1)
        with self.assertRaises(RuntimeError): runner()
        self.assertEqual(runner.attempts, 2)
    def test_access_errors_are_not_retried(self):
        def call(): raise RuntimeError('Gemini access denied.')
        runner = self.runner(call)
        with self.assertRaises(RuntimeError): runner()
        self.assertEqual(runner.attempts, 1)
        self.assertEqual(self.now, 0)

if __name__ == '__main__': unittest.main()


def test_optional_context_is_scored_only_when_annotated():
    from run import annotated_prediction
    prediction={'intent':'meal_log','meal_type':'lunch','notes':'Cafe'}
    assert annotated_prediction(prediction,{'intent':'meal_log'})=={'intent':'meal_log'}
    assert annotated_prediction(prediction,{'intent':'meal_log','meal_type':'dinner'})=={'intent':'meal_log','meal_type':'lunch'}
    assert prediction['notes']=='Cafe'  # Keep the raw provider prediction intact.
