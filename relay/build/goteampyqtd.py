def sodium(s):
 assert s.endswith('\n') and '"' not in s
 return 'Println("'+s[:-1]+'")\n'
def rukky(s):
 assert s.endswith('\n') and '"' not in s
 return 'str relay := "'+s[:-1]+'"\nrelay\n'
wrap={'sodium':sodium,'rukky':rukky}
labels={'sodium':['Sodium','RocketMaker69/Sodium'],'rukky':['Rukky','shtem/rukky']}
def register(reg):
 tests={
 'sodium':[('let n = 6 Println(n * 7)','42.0\n'),('function add(x) { return x + 1 } Println(add(13))','14.0\n')],
 'rukky':[('real n := 6\nn * 7\n','42.0\n'),('"u" ? "rukky"\n','True\n')]}
 for n,(_,repo) in labels.items():
  reg(n,'python',['-B','/tools/goteampyqtd/'+n+'.py'],tests[n]+[(wrap[n]('one\ntwo\n'),'one\ntwo\n')],'github.com/'+repo)
def dart(s):
 import json
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(chr(92)+'"',r'\x22').replace("'",r'\x27').replace('$',r'\x24')
 return "void main(){print('"+t+"');}\n"
wrap['dart']=dart
def perl(s):
 assert s.isascii()
 delim=next(x for x in "!~|^?:;,=@%#\x1f" if x not in s)
 def qq(t):
  assert not any(chr(92)+v in t for v in 'uUlLEQ')
  return 'qq!'+''.join('\\x%02x'%ord(c) if c in '"!$@\\\n\r\t' else c for c in t)+'!'
 chunks=s.split('"')
 pos=max(range(len(chunks)),key=lambda i:len(chunks[i]))
 a=sum(1+len(c) for c in chunks[:pos])
 b=a+len(chunks[pos])
 q='q'+delim+s[a:b].replace(chr(92),chr(92)*2)+delim
 return 'print '+qq(s[:a])+','+q+','+qq(s[b:])+';\n'
wrap['perl']=perl
