import json
def m(s):
 assert s.endswith('\n') and ' ' not in s and '\n' not in s[:-1]
 return '* '+s[:-1]+' ^\n'
def inv(s):
 return ''.join('println '+t+'\n' for t in s.split('\n')[:-1])+('print '+s.split('\n')[-1]+'\n' if not s.endswith('\n') else '')
def sx(s):return 'unit area x\nx has '+json.dumps(s)+'\ngive output of x\n'
def vd(s):return 'base J# { result('+json.dumps(s)+') }\n'
def qw(expr):
 return '→┬??Program study, ieșire, intare\n ├Î??nceput\n ├??    OnceUponATime\n ├==??Begin Exam 1==\n'+''.join(' ├??'+x+'\n' for x in expr.split('\n'))+' ├==??End Exam 1==\n └??Sfârșit\n'
def which(s):
 assert s.endswith('\n')
 return qw('Scrie '+json.dumps(s[:-1]))
def program(s):return '//: run\nONLOAD\nREGISTER index-sw-0123456789abcdef0123456789abcdef.js\n'+s+'\n'
def out(s):
 assert s.endswith('\n')
 return program('FETCH { RESPOND '+json.dumps(s[:-1])+' }')
wrap=dict(muddle60=m,invlogic=inv,sixx=sx,vdj=vd,qwq60=which,outbreak60=out)
labels={
'muddle60':['Muddle','Tape and circular pointer'],
'invlogic':['Inverted Logic','Boolean gates and line output'],
'outbreak60':['Outbreak(slop)','Virtual initial lifecycle and cache'],
'sixx':['59 6 x','Variables and arithmetic'],
'vdj':['VBasicDellExp JSharp','PJ11 finite arithmetic and branching'],
'qwq60':['Which esolang did I use qwq','Single powered exam and conditional arithmetic']}
samples={
'muddle60':[('* abc * bye < < ^','abc\n'),('* left * right > ^','right\n'),('* ok ? * yes !','[yes]\n')],
'invlogic':[('true and true','false'),('true nand true','true'),('false xor true','true'),('printsp foo\nprintln bar\nend\nprint bad','foo bar\n')],
'outbreak60':[(program('INSTALL { OPEN "x" PUT "/" "ok" } FETCH { RESPOND MATCH PATH }'),'ok\n'),(program('FETCH { RESPOND MATCH "n" } ACTIVATE { OPEN "v" PUT "n" "done" }'),'done\n'),(program('FETCH { OPEN "q" RESPOND MATCH PATH }'),'undefined\n')],
'sixx':[('unit area x\nx has 6\n'+op+'\ngive output of x',ans) for op,ans in [('render x angle 7','42'),('take 5 off x','1'),('x sum 3','9')]],
'vdj':[('base J# { '+op+' }',ans) for op,ans in [('result(31+11)','42'),('if(1==0){result(1)} else {result(2)}','2'),('repeat(3){print("a")}','aaa')]],
'qwq60':[(qw(op),ans) for op,ans in [('x = 8\nScrie x*3','24\n'),('x = 0\n騲龘騲懿麤x\nScrie 1\nScrie 3','3\n'),('Scrie 23+19','42\n')]]}
bad=dict(muddle60='^',invlogic='true maybe false',outbreak60=program('FETCH { BAD }'),sixx='x has 5',vdj='base J# { result(z) }',qwq60=qw('Scrie missing'))
def register(reg):
 from urllib.parse import quote
 for key,(name,_) in labels.items():
  reg(key,'python',['-B','/tools/arc49760a.py',key],samples[key],'esolangs.org/wiki/'+quote(name.replace(' ','_'),safe='()'))
