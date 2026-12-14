"""Minimal experimental MCP stdio subset. Local trusted user only."""
import json,sys,os
from .core import Store,execute,TOOLS
STR={'type':'string'}; ARR={'type':'array','items':STR}
def schema(props, required): return {'type':'object','properties':props,'required':required,'additionalProperties':False}
SPECS={
 'remember':('Store explicit synthetic memory or propose conflict',schema({'key':STR,'value':STR,'source':STR},['key','value','source'])),
 'recall':('Retrieve relevant non-conflicting memories',schema({'query':STR},['query'])),
 'list_conflicts':('View pending conflicts',schema({},[])),
 'draft_skill':('Propose a skill; approval remains local',schema({'name':STR,'instructions':STR,'tools':ARR,'sources':ARR},['name','instructions','tools','sources'])),
 'get_context':('Retrieve bounded memories, skills and permitted tools',schema({'task':STR},['task'])),
 'list_tools':('List read-only demo capabilities',schema({},[])),
 'execute_tool':('Execute only an allowlisted synthetic tool',schema({'name':STR,'args':{'type':'object'}},['name','args']))}
VERSIONS={'2024-11-05','2025-03-26','2025-06-18','2025-11-25'}
class Server:
 def __init__(self,store): self.store=store; self.initialized=False; self.ready=False
 def handle(self,m):
    if not isinstance(m,dict) or m.get('jsonrpc')!='2.0': return {'jsonrpc':'2.0','id':None,'error':{'code':-32600,'message':'Invalid request'}}
    method=m.get('method'); i=m.get('id'); p=m.get('params',{}); out={'jsonrpc':'2.0','id':i}
    if 'id' not in m:
        if method=='notifications/initialized' and self.initialized: self.ready=True
        return None
    try:
        if not isinstance(p,dict): raise ValueError('Invalid params')
        if method=='initialize':
            self.initialized=True; v=p.get('protocolVersion'); result={'protocolVersion':v if isinstance(v,str) and v in VERSIONS else '2025-11-25','capabilities':{'tools':{}},'serverInfo':{'name':'panrecall-local','version':'0.1.0'}}
        elif method=='ping': result={}
        elif not self.ready: raise ValueError('Initialize first')
        elif method=='tools/list': result={'tools':[{'name':k,'description':v[0],'inputSchema':v[1]} for k,v in SPECS.items()]}
        elif method=='tools/call':
            try:
                name=p.get('name'); args=p.get('arguments',{}); spec=SPECS.get(name)
                if not spec or not isinstance(args,dict) or set(args)!=set(spec[1]['required']): raise ValueError('Unknown tool or invalid arguments')
                funcs={'remember':self.store.remember,'recall':self.store.recall,'list_conflicts':self.store.conflicts,'draft_skill':self.store.draft_skill,'get_context':self.store.context,'list_tools':lambda:TOOLS,'execute_tool':execute}
                value=funcs[name](**args); result={'content':[{'type':'text','text':json.dumps(value,ensure_ascii=False,allow_nan=False)}]}
            except (ValueError,TypeError,KeyError,OverflowError) as e: result={'content':[{'type':'text','text':'Request denied: '+str(e)}],'isError':True}
        else: return {**out,'error':{'code':-32601,'message':'Method not found'}}
        return {**out,'result':result}
    except (ValueError,TypeError): return {**out,'error':{'code':-32602,'message':'Invalid request parameters or state'}}
def main():
    path=os.environ.get('PANRECALL_DB','local-data/panrecall.sqlite'); workspace=os.environ.get('PANRECALL_WORKSPACE','demo'); s=Server(Store(path,workspace))
    for line in sys.stdin:
        try:
            if len(line)>65536: raise ValueError('Message too large')
            result=s.handle(json.loads(line))
        except (ValueError,TypeError): result={'jsonrpc':'2.0','id':None,'error':{'code':-32700,'message':'Invalid JSON or oversized message'}}
        if result is not None: print(json.dumps(result,ensure_ascii=False),flush=True)
if __name__=='__main__': main()
