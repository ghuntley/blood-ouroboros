import json
def aetherc(s):
 return 'print('+json.dumps(s,ensure_ascii=False)+')\n'
wrap={'aetherc':aetherc}
labels={'aetherc':['Aetherc','Independent Aetherc subset / CPython WASI']}
def register(reg):
 reg('aetherc','python',['-B','/tools/pulse47a/run.py'],[('const a = "sun"\nlocal b = a.."light"\nprint(b..a)', 'sunlightsun'), ('const n = 39\nprint(n+3)', '42')],'esolangs.org/w/index.php?title=Aetherc&oldid=192439')
