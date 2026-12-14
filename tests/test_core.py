import unittest,tempfile,subprocess,sys,json,os
from pathlib import Path
from panrecall.core import Store,execute
class TestCore(unittest.TestCase):
 def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'test.sqlite'; self.s=Store(self.path)
 def tearDown(self): self.tmp.cleanup()
 def seed(self): return self.s.remember('budget','40000','synthetic')['id']
 def conflict(self): self.seed(); return self.s.remember('budget','50000','fixture')['conflict_id']
 def test_persistence(self): self.seed(); self.assertEqual(Store(self.path).recall('budget')['memories'][0]['value'],'40000')
 def test_duplicate(self): self.seed(); self.assertEqual(self.s.remember('budget','40000','fixture')['status'],'duplicate')
 def test_pending(self): self.conflict(); self.assertEqual(self.s.recall('budget')['memories'],[])
 def test_update(self): self.s.resolve(self.conflict(),'UPDATE'); self.assertEqual(self.s.recall('budget')['memories'][0]['value'],'50000')
 def test_add(self): self.s.resolve(self.conflict(),'ADD'); self.assertTrue(self.s.recall('budget')['warnings']); self.assertFalse(self.s.recall('budget')['memories'])
 def test_ignore(self): self.s.resolve(self.conflict(),'IGNORE'); self.assertEqual(self.s.recall('budget')['memories'][0]['value'],'40000')
 def test_review(self): self.s.resolve(self.conflict(),'REVIEW'); self.assertEqual(self.s.conflicts()[0]['status'],'review')
 def test_stale(self): i=self.conflict(); j=self.s.remember('budget','60000','fixture')['conflict_id']; self.s.resolve(i,'UPDATE'); self.assertRaises(ValueError,self.s.resolve,j,'UPDATE')
 def test_workspace(self): self.seed(); self.assertFalse(Store(self.path,'other').recall('budget')['memories'])
 def test_skill(self): i=self.seed(); j=self.s.draft_skill('budget','compare budget',['calculate_variance'],[i])['id']; self.assertFalse(self.s.context('budget')['skills']); self.s.approve_skill(j); self.assertTrue(self.s.context('budget')['skills']); self.s.remember('budget','50000','fixture'); self.assertFalse(self.s.context('budget')['skills'])
 def test_forget(self): i=self.seed(); j=self.s.draft_skill('budget','compare budget',[],[i])['id']; self.s.approve_skill(j); self.s.forget('budget'); self.assertFalse(self.s.context('budget')['skills']); self.assertFalse(self.s.recall('budget')['memories'])
 def test_invalid_skill(self): self.assertRaises(ValueError,self.s.draft_skill,'../bad','x',[],[]); self.assertRaises(ValueError,self.s.draft_skill,'bad','x',['shell'],[])
 def test_tools(self): self.assertEqual(execute('calculate_variance',{'budget':40000,'actual':45000})['variance_percent'],12.5); self.assertRaises(ValueError,execute,'shell',{}); self.assertRaises(ValueError,execute,'calculate_variance',{'budget':0,'actual':1}); self.assertRaises(ValueError,execute,'read_demo_csv',{'path':'../x'})
 def test_stdio(self):
  messages=[{'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2025-11-25'}},{'jsonrpc':'2.0','method':'notifications/initialized'},{'jsonrpc':'2.0','id':2,'method':'tools/list'},{'jsonrpc':'2.0','id':3,'method':'tools/call','params':{'name':'remember','arguments':{'key':'budget','value':'40000','source':'fixture'}}},{'jsonrpc':'2.0','id':4,'method':'tools/call','params':{'name':'approve_skill','arguments':{}}},{'jsonrpc':'2.0','id':5,'method':'tools/call','params':{'name':'recall','arguments':{'query':'budget'}}}]
  out=subprocess.run([sys.executable,'-m','panrecall.mcp_server'],input='\n'.join(map(json.dumps,messages))+'\n',text=True,capture_output=True,env={**os.environ,'PANRECALL_DB':str(self.path)},check=True,timeout=10); r=[json.loads(x) for x in out.stdout.splitlines()]; self.assertEqual(len(r),5); self.assertTrue(r[3]['result']['isError']); self.assertIn('40000',r[4]['result']['content'][0]['text']); self.assertNotIn('approve_skill',[t['name'] for t in r[1]['result']['tools']])
if __name__=='__main__':unittest.main()
