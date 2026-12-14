import argparse,json,os
from .core import Store
p=argparse.ArgumentParser(description='PanRecall local synthetic-data CLI')
p.add_argument('--db',default=os.environ.get('PANRECALL_DB','local-data/panrecall.sqlite')); p.add_argument('--workspace',default=os.environ.get('PANRECALL_WORKSPACE','demo'))
s=p.add_subparsers(dest='cmd',required=True)
for name,fields in [('remember',['key','value','source']),('recall',['query']),('conflicts',[]),('resolve',['id','action']),('forget',['key']),('context',['task']),('approve',['id']),('draft',['name','instructions'])]:
 a=s.add_parser(name)
 for f in fields:a.add_argument(f)
 if name=='draft':a.add_argument('--tools',nargs='*',default=[]);a.add_argument('--sources',nargs='*',default=[])
a=p.parse_args(); st=Store(a.db,a.workspace); d=vars(a); cmd=d.pop('cmd'); d.pop('db');d.pop('workspace')
try: print(json.dumps({'remember':st.remember,'recall':st.recall,'conflicts':st.conflicts,'resolve':st.resolve,'forget':st.forget,'context':st.context,'approve':lambda id:st.approve_skill(id),'draft':st.draft_skill}[cmd](**({'i':d['id'],'action':d['action']} if cmd=='resolve' else d)),indent=2,ensure_ascii=False))
except (ValueError,TypeError) as e: p.exit(2,str(e)+'\n')
