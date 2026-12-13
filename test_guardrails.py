import unittest
from unittest.mock import Mock
from tempfile import TemporaryDirectory
from pathlib import Path
from guardrails import Guardrails, GuardrailViolation, approved_publish

class GuardTests(unittest.TestCase):
    def test_steps(self):
        f=Mock(); g=Guardrails(max_steps=1); g.register('search',f); g.seal(); g.call('search')
        with self.assertRaises(GuardrailViolation): g.call('search')
        self.assertEqual(f.call_count,1)
    def test_allowlist(self):
        g=Guardrails(); g.seal()
        with self.assertRaises(GuardrailViolation): g.call('send_email')
        with self.assertRaises(GuardrailViolation): g.register('search',Mock())
    def test_cost(self):
        f=Mock(); g=Guardrails(budget='0.000001'); g.register('analyse',f); g.seal()
        with self.assertRaises(GuardrailViolation): g.call('analyse',messages=[],max_completion_tokens=4000)
        f.assert_not_called()
    def test_cumulative_cost(self):
        f=Mock(); g=Guardrails(budget='0.008'); g.register('analyse',f); g.seal()
        g.call('analyse',messages=[],max_completion_tokens=4000)
        with self.assertRaises(GuardrailViolation): g.call('analyse',messages=[],max_completion_tokens=4000)
        self.assertEqual(f.call_count,1)
    def test_approval(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'x.md'; g=Guardrails(); g.register('publish',approved_publish); g.seal()
            with self.assertRaises(GuardrailViolation):g.call('publish',p,'report',confirm=lambda _: 'no')
            self.assertFalse(p.exists());g.call('publish',p,'report',confirm=lambda _: 'PUBLISH');self.assertEqual(p.read_text(),'report')
