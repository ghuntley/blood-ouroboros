import json,re
def gene(s):
 assert s.isascii()
 return 'o"'+re.sub('["@\n\r]',lambda m:'@%02X'%ord(m[0]),s)+'"\n'
def enc(w):return ' '.join('f'*(ord(c)-96) for c in w)
def dan(s):
 assert s.endswith('\n')
 return ''.join(enc('print')+' '+x+'\n' for x in s[:-1].split('\n'))
def thr(s):
 assert '"' not in s
 return 'o."'+s+'"\n'
def sym(s):
 assert s.endswith('\n')
 return "  '' $s\n"+''.join('  + '+("X'%02X'"%ord(x) if x in "'\"|\r\n" else "'"+x+"'")+' $s\n' for x in re.split(r"""([\r\n'"|])""",s[:-1]) if x)+'  $s []\n'
def oql(s):
 return 'element(list('+json.dumps(s)+'))\n'
def cell(s):
 assert s.isascii()
 t='+'.join('['+str(ord(x))+']' if x in '"\r\n' else '"'+x+'"' for x in re.split('(["\r\n])',s) if x)
 return 'I=1;\nO=C;\nN,1,N:N,N,'+t+';\n(p,q),N,N:N,p,q;\n'
wrap=dict(danica05=dan,genewrath=gene,threads05=thr,symsyn=sym,oql05=oql,celltail=cell)
labels={
'genewrath':['Genewrath','B<I> data stacks, push and reassignment / CPython WASI'],
'danica05':['Danica','Unary letter opcodes and comparisons / CPython WASI'],
'threads05':['Threads','Counter, bounded loops and serial task queue / CPython WASI'],
'symsyn':['Symsyn','Word and ANSI register machine with hex literals / CPython WASI'],
'oql05':['OQL','ODMG collection queries and singleton extraction / CPython WASI'],
'celltail':['Celltail','Rightwards rule and list transmission profile / CPython WASI']}
refs=['esolangs.org/wiki/Genewrath','esolangs.org/w/index.php?title=Danica&oldid=93082','esolangs.org/wiki/Threads','symsyn.qsys.us/','pldb.io/concepts/object-query-language.html','esolangs.org/wiki/Celltail']
tests={
'genewrath':[('d#x#B<I>"BC"p#x#%[65]o#x#','ABC'),('d#x#B<I>"ab"r#x#"cd"p#x#%[64]+o#x#','Acd')],
'danica05':[(enc('compare')+' apple apple','True\n'),(enc('greater')+' 12 15','False\n'),(enc('small')+' 3 14','True\n')],
'threads05':[('a (.3 a a) s o','6'),('t.[a a a o]','3'),('(.3 o."abc")','abcabcabc')],
'symsyn':[('X : 6\n  + 7 X\n  + X\n  ~ X $s\n  $s []','14\n'),("  'foo' $s\n  + 'bar' $s\n  #$s X\n  ~ X $t\n  $t []",'6\n')],
'oql05':[('count(set(3,4,4,5))','3'),('sum(bag(2,4,4))','10'),('max(list(19,22,8))','22')],
'celltail':[('I=2;O=N;N,2,N:N,1,3; x,N,N:N,x*2,N;','1,6'),('I=3;O=C;N,3,N:N,65,[66,67];(p,q),N,N:N,p,q;','ABC')]}
def register(reg):
 for k,ref in zip(labels,refs):
  reg(k,'python',['-B','/tools/arc49705a/execute.py',k],tests[k]+[(wrap[k]('e;fg\nxyz\n'),'e;fg\nxyz\n')],ref)
