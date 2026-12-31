import json
def jora(s):
 assert s.endswith('\n')
 # A separate string prevents Jora consuming following hex digits.
 data=json.dumps(s[:-1],ensure_ascii=True)[1:-1].replace("'",r"\'").replace(r'\"',r"'+'\x22'+'")
 return "'"+data+"'\n"
def xlf(s):
 assert s.endswith('\n') and '"' not in s and not s.endswith('\\\n')
 return '"'+s[:-1]+'"\n'
wrap={'jora':jora,'xlformula':xlf}
rows=[
 ('jora','Jora','jora','1.0.0-beta.16',[('[1,2,3].( $ * 7 )','7,14,21\n'),('[35,7].sum()','42\n'),('"hello"','hello\n')]),
 ('xlformula','Excel formulas (subset)','hot-formula-parser','4.0.0',[('IF(7>4,6*7,13)','42\n'),('SUM(1,2,3)','6\n'),('"hello"&CHAR(33)','hello!\n')])
]
labels={i:[label,pkg+' / QuickJS'] for i,label,pkg,ver,tests in rows}
def register(reg):
 for i,label,pkg,ver,tests in rows:
  reg(i,'qjs',['--std','--script','/tools/worldjsa-'+i+'.js'],tests,'www.npmjs.com/package/'+pkg+'/v/'+ver)
