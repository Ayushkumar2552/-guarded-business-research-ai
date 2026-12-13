"""Offline demonstration of all four controls, with no API calls."""
from pathlib import Path
from tempfile import TemporaryDirectory
from guardrails import Guardrails, GuardrailViolation, approved_publish


def blocked(action):
    try: action()
    except GuardrailViolation as exc: print('BLOCKED:', exc)
    else: raise AssertionError('Expected a guardrail violation')


def main():
    print('1. STEP LIMIT')
    g = Guardrails(max_steps=1)
    g.register('search', lambda: 'Mock search successful'); g.seal()
    print(g.call('search')); blocked(lambda: g.call('search'))
    print('\n2. ALLOWED TOOLS')
    blocked(lambda: g.call('send_email'))
    print('\n3. COST CAP')
    g = Guardrails(budget='0.000001')
    g.register('analyse', lambda **kw: (_ for _ in ()).throw(AssertionError('API must not execute'))); g.seal()
    blocked(lambda: g.call('analyse', messages=[{'role':'user','content':'Research Google'}],max_completion_tokens=4000))
    print('\n4. HUMAN APPROVAL')
    with TemporaryDirectory() as temp:
        p=Path(temp)/'release.md'
        g=Guardrails(); g.register('publish', approved_publish); g.seal()
        blocked(lambda:g.call('publish',p,'# Demo report',confirm=lambda _: 'NO'))
        assert not p.exists()
        g.call('publish',p,'# Demo report',confirm=lambda _: 'PUBLISH')
        assert p.read_text(encoding='utf-8')=='# Demo report'
        print('APPROVED: local release written after consent')
    print('\nAll four demonstrations passed (offline).')

if __name__=='__main__': main()
