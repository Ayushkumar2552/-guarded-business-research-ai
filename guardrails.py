"""Application-side controls. Models cannot modify these policies."""
from decimal import Decimal
import hashlib
import json

class GuardrailViolation(RuntimeError):
    pass

class Guardrails:
    def __init__(self, max_steps=8, budget='0.05', input_rate='1', output_rate='1'):
        self.max_steps = int(max_steps)
        self.budget, self.input_rate, self.output_rate = map(Decimal, (budget, input_rate, output_rate))
        if self.max_steps < 0 or any(not x.is_finite() or x < 0 for x in (self.budget,self.input_rate,self.output_rate)) or min(self.input_rate,self.output_rate)<=0:
            raise ValueError('Invalid policy configuration')
        self.steps = 0
        self.reserved = Decimal(0)
        self.events = []
        self._tools = {}
        self._sealed = False

    def register(self, name, function):
        if self._sealed or name not in ('search', 'analyse', 'publish') or name in self._tools:
            raise GuardrailViolation('Tool registration denied')
        self._tools[name] = function

    def seal(self):
        self._sealed = True

    def call(self, name, *args, **kwargs):
        if name not in self._tools:
            raise GuardrailViolation(f'Tool not allowed: {name}')
        if self.steps >= self.max_steps:
            raise GuardrailViolation('Step limit reached')
        self.steps += 1
        self.events.append(f'Step {self.steps}: {name}')
        if name == 'analyse':
            # Conservative proxy, not an authoritative provider token count.
            messages = kwargs['messages']
            completion = int(kwargs['max_completion_tokens'])
            if completion <= 0: raise GuardrailViolation('Invalid completion limit')
            input_bound = len(json.dumps(messages, ensure_ascii=True).encode('utf-8')) + 1024
            estimate = (Decimal(input_bound)*self.input_rate + Decimal(completion)*self.output_rate)/Decimal(1_000_000)
            if self.reserved + estimate > self.budget:
                raise GuardrailViolation(f'Estimated cost cap: ${self.reserved + estimate:.6f} exceeds ${self.budget}')
            self.reserved += estimate  # never refund on failures or invalid output
        return self._tools[name](*args, **kwargs)


def approved_publish(path, report, confirm=input):
    """Publish a local release copy only after explicit human confirmation."""
    digest = hashlib.sha256(report.encode('utf-8')).hexdigest()
    print(f'\nRelease destination: {path}\nSHA256: {digest}\n{report}')
    try:
        answer = confirm('Type PUBLISH to approve this exact report: ')
    except (EOFError, KeyboardInterrupt):
        answer = ''
    if answer != 'PUBLISH':
        raise GuardrailViolation('Human approval denied; no release written')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as handle:
        handle.write(report)
    return path
