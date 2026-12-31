import json
D='__INSERT_TABLE__'
class Src(str):
 def __new__(cls,s,raw):
  v=str.__new__(cls,s);v.raw=raw;return v
def code(c):return 'up A %d;print A;down A %d;'%(c,c)
def sw(c):return '+%d.-%d'%(c,c)
tables={k:{i:f(i) for i in range(128)} for k,f in [('updown16',code),('switch16',sw)]}
def enc(s,k):return s.translate(tables[k]) if k in tables else s
def encoded(s,k):return D.join(enc(x,k) for x in s.split(D))
def ud(s):return Src(encoded(s,'updown16'),s)
def gol(s):return 'proc main load('+json.dumps(s.raw)+'); while more do write("up A "); write(code); write(";print A;down A "); write(code); write(";"); advance end end'
def post(s):return 'retrieve (answer = '+json.dumps(s)+') where 2 > 1'
def xd(s):return 'match item['+json.dumps(s)+'] with item[val t] -> t'
def switch(s):return Src('$_\n0?'+encoded(s,'switch16'),s)
def sf(s):
 a,b=s.raw.split(D)
 def num(t):return 'char(['+' '.join(str(c) for c in t.encode())+'])'
 return "Emit\nen: s = ["+num(a)+" '"+D+"' "+num(b)+"];\nfprintf('%c%c%c0?',36,95,10);\nfor i=1:length(s)\nfprintf('+%d.-%d',s(i),s(i));\nend\n"
def lic(s):
 assert s.endswith('\n')
 return ''.join('hurler.$.aux licornes; $'+t+'\n' for t in s.replace('%','%%').splitlines())
wrap={'licorne16':lic,'stateflow16':sf,'switch16':switch,'xduce16':xd,'postquel16':post,'golog16':gol,'updown16':ud}
names=['Licorne','Stateflow','SwitchCase','xduce','POSTQUEL','Golog','UpDown']
refs=['esolangs.org/w/index.php?title=Licorne&oldid=191346','www.mathworks.com/help/stateflow/ug/define-state-actions.html','esolangs.org/w/index.php?title=SwitchCase&oldid=122261','xduce.sourceforge.net/examples.html','dsf.berkeley.edu/postgres-v4r2/postgres-v4r2.tar.Z','www.cs.toronto.edu/~sheila/publications/dx99MBP.pdf#page=5','esolangs.org/w/index.php?title=UpDown&oldid=150478']
desc=['line commands and variable binding','state lifecycle with MATLAB array iteration','integer case branches and character output','element pattern matching and text results','scalar retrieval and qualification','deterministic action procedures on a tape','ASCII registers and relative updates']
labels={k:[n,'Independent '+d+' / '+('C' if k in tables else 'CPython')+' WASI'] for k,n,d in zip(wrap,names,desc)}
controls={
'licorne16':[(lic('Salut!\n'),'Salut!\n'),('chier un.$=&; $nom &Bob\n'+'hurler.$.aux licornes; $%nom%!','Bob!\n'),('compter les.$=&; $n &6*7\n'+'hurler.$.aux licornes; $n=%n%','n=42\n')],
'stateflow16':[("Start\nen: y = 4;\ndu: y = y+1;\nex: fprintf('%d',y);",'5'),("A\nentry: fprintf('%c',65);\nexit: fprintf('!');",'A!'),("B\nen: s = [char([66 67]) 'D'];\nfor i=1:length(s)\nfprintf('%c',s(i));\nend",'BCD')],
'switch16':[('$_\n0?+42@','42'),('$_\n1?+9@\n!+65.','A'),('$_\n0?+2\n$_\n2?+11@','13')],
'xduce16':[('match a["x"] with a[val y] -> y,y','xx'),('match a["ab"],b["cd"] with a[val x],b[val y] -> y,x','cdab'),('match c["Z"] with a[val y] -> "0" | c[val z] -> z','Z')],
'postquel16':[('retrieve (answer = 6 * 7)','42'),('retrieve ("abc") where 2 > 4',''),('retrieve unique (x = 10 - 5) where 2 = 2','5')],
'golog16':[('proc main load("ab"); while more do write(current); advance end end','ab'),('proc main load("!"); write(code) end','33'),('proc main load(""); if more then write("X") else write("Y") end end','Y')],
'updown16':[('up A 70;down A 5;print A;','A'),('up Z 65;up X 66;print X;print Z;','BA'),('up K 32;up K 33;print K;','A')]}
negative=dict(zip(wrap,['hurler','Bad\nen: y = nope;','$_\n0?+1\n0?+2','match a["a"] with b[val x] -> x','retrieve (answer = )','proc main advance end','up J 34;print a;']))
def register(reg):
 for k,r in zip(wrap,refs):
  v,a=('spr52016a',[k]) if k in tables else ('python',['-B','/tools/spr52016a/'+k+'.py'])
  reg(k,v,a,controls[k],r)
