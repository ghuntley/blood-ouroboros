import re,json
def gno(s):
 assert '\r' not in s
 mark=next(x for x in ('ZQZ','ZRZ','ZSZ','ZTZ') if x not in s)
 # prefer unused ASCII punctuation to keep the literal compact
 for x in '~^@':
  if x not in s:mark=x;break
 v=json.dumps(s.replace(chr(92),mark)).replace(chr(96),r'\u0060')
 return 'package relay\nimport "strings"\nfunc Render(path string) string {\nreturn strings.ReplaceAll('+v+', '+json.dumps(mark)+', "\\\\")\n}\n'
wrap={'gno':gno}
labels={'gno':['Gno','Original local realm Render interpreter / WASI Python']}
def register(reg):
 reg('gno','python',['-B','/tools/comet55c/run.py'],[
 ('package hello\nfunc Render(path string) string { return "path:" + path }','path:'),
 ('package meter\nimport "strconv"\nvar n int = 3\nfunc Value(_ realm) int { return n }\nfunc Render(path string) string { return strconv.Itoa(Value(cross)) }','3'),
 ('package app\nimport "strconv"\nfunc twice(v int) int { return v*2 }\nfunc Render(path string) string { return strconv.Itoa(twice(21)) }','42'),
 (gno('『abc』\n`!'),'『abc』\n`!')],'docs.gno.land/builders/quickstart')
