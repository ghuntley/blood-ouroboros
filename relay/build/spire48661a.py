import json
def fg(s):
 return json.dumps(s)+'\n'
def cedar(s):
 assert s.endswith('\n')
 return 'include IO.\nIO::puts << '+json.dumps(s[:-1])+'.\n'
def stu(s):
 assert '"' not in s and '\n' not in s and '\r' not in s
 return 'Stu wants to tell you something: "'+s+'"\n'
def quende(s):
 assert s.endswith('\n') and s.isascii()
 return "anta '"+s[:-1].replace('\\','\\\\').replace('"','\\x22').replace("'","\\'").replace('\n','\\n').replace('\r','\\r')+"'"
def change(s):
 assert '\n' not in s
 result=''
 for ch,p in [("'",'&sq;'),('\\','&bs;')]:
  if ch not in s:continue
  while p in s:p='&'+p
  s=s.replace(ch,p)
  result+='("'+p+'")("'+ch+'")'
 return "'"+s+"'"+result+'\n'
def galang(s):
 import re
 return ''.join(('!"'+str(ord(r))+'",' if r in ["'",'\n','\r'] else "!'"+r+"',") for r in re.findall("[^'\\n\\r]+|['\\n\\r]",s))
wrap={'finitegroups':fg,'cedarmm':cedar,'stu':stu,'quende':quende,'change':change,'galang61':galang}
labels={
 'finitegroups':['Finite Groups','Cyclic group products and inverses / CPython WASI'],
 'cedarmm':['Cedar--','Procedural IO, assignment and arithmetic subset / CPython WASI'],
 'stu':['Stu','Conditional output and control flow / CPython WASI'],
 'quende':['Quendë','Decimal rational and text statements / CPython WASI'],
 'change':['Change','Substitution and variable expressions / CPython WASI'],
 'galang61':['Galang!!','String, stack and simple loop subset / CPython WASI']}
revs=dict(finitegroups=170334,cedarmm=128492,stu=110843,quende=207774,change=123012,galang61=162517)
tests={
'finitegroups': [('let a = "abc" r : C[a] = "b" in ra','bca'),('let a = "0123" r : C[a] = "3" in -r','1'),('"a" "b"','ab')],
'cedarmm':[('include IO.\n19 + 23 >> x.\nIO::puts << x.','42\n'),('include IO.\n7 >> b.\nIO::puts << b - 3.','4\n'),('include IO.\n"book" >> t.\nIO::puts << t.','book\n')],
'stu':[('Stu wants to tell you something: "ab" "cd" if "x" and "x" are similar.','abcd'),('Stu wants to tell you something: "no" if "1" and "2" are similar.\nStu wants to tell you something: "yes"','yes'),('Stu wants to leave now.\nStu wants to tell you something: "late"','')],
'quende':[('na x = 4 per 6\nanta x + 2','8/3\n'),('anta "cat" + "dog"','catdog\n'),('anta 3 * 7','21\n')],
'change':[('"hello"(\'e\')(\'o\')','hollo'),('v = "abcd"\nv("bc")("B")("a")("z")','zBd'),('"aaab"("a")("")','b')],
'galang61':[('!!2!/+,,','32'),('!3[!!/,!/-]','321'),('!"65",','A')]}
negative=dict(finitegroups='let a = "abc" r : C[a] = "d" in ra',cedarmm='IO::puts << 2.',stu='Stu wants to go home now.',quende='anta 5 per 0',change='"hello"("x")',galang61="!'open")
def register(reg):
 for k,v in labels.items():
  reg(k,'python',['-B','/tools/spire48661a.py',k],tests[k],f'esolangs.org/w/index.php?title={v[0].replace(" ","_")}&oldid={revs[k]}')
