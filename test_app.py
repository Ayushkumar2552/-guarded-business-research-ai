import unittest
from app import collect,validate,render
class Tests(unittest.TestCase):
    def setUp(self):
        self.sources=[dict(id=1,title='Official',url='https://example.com',evidence='Demo')]
        self.data={k:[dict(text='Demo',source_ids=[1],status='supported')] for k in ('products','customers','online_presence')}
        self.data['growth_ideas']=[dict(text=f'Idea {i}',source_ids=[1],status='proposal') for i in range(3)]
    def test_collect(self):
        rows,w=collect('Demo',lambda *a,**k:[dict(href='https://example.com',body='Demo',title='Official')]); self.assertEqual(len(rows),1)
    def test_failure(self):
        def fail(*a,**k): raise RuntimeError()
        rows,w=collect('Demo',fail); self.assertEqual(len(w),4)
    def test_valid(self): self.assertEqual(validate(self.data,self.sources),self.data)
    def test_invalid(self):
        self.data['products'][0]['source_ids']=[999]
        with self.assertRaises(ValueError): validate(self.data,self.sources)
    def test_render(self):
        self.data['customers'][0].update(status='unverified',source_ids=[])
        report=render('Demo',self.data,self.sources,[]); self.assertIn('UNVERIFIED',report); self.assertIn('https://example.com',report); self.assertEqual(report.count('**Proposal:**'),3)
if __name__=='__main__': unittest.main()
