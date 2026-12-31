D='__INSERT_TABLE__'
class Code(str):pass
def encode(s,f,start='',end=''):
 t=Code(start+D.join(''.join(map(f,a)) for a in s.split(D))+end)
 t.raw=s
 return t
digits='0123456789abcdefX'
def alphabet(s):return sorted(set(s.replace(D,'')+digits))
def q(c):
 if c in '01':return c
 return '.u'+''.join('eu' if v=='1' else 'e' for v in bin(ord(c))[3:])+'!'
def hilltop(s):
 t=Code('appRelay\n  .txtResult\n    :txtValue = '+s+'\n    :numCenterX = 50\n    :numCenterY = 50')
 if isinstance(s,Code):
  # The last three input characters are decoded as a separate visible-text expression operand.
  suffix=''.join(map(q,s.raw[-3:]))
  t=Code(t.replace('appRelay','appRelay\n  .txtTail\n    :txtValue = '+suffix+'\n    :boolVisible = No').replace(s,s[:-len(suffix)]+' + .txtTail'))
 t.raw=s
 return t
def r(c):return '"'+c.replace('^','^^').replace('"','^"').replace('\n','^/')+'"'
def orca(s):
 raw=s.raw.raw[:-3]
 a,b=s.split(''.join(map(q,raw.split(D)[0]))+D+''.join(map(q,raw.split(D)[1])))
 return 'REBOL [] prin '+r(a)+' foreach c '+r(raw)+' [prin select ['+' '.join('#'+r(c)+' '+r(q(c)) for c in alphabet(raw))+'] c] prin '+r(b)
def stack(n):
 if n<10:return str(n)
 return min([stack(n//d)+str(d)+'*'+(str(n%d)+'+' if n%d else '') for d in (9,8,7,6,5)],key=len)
def f(c):return stack(ord(c))+'!'
def module(body):return 'basic geometry module relay();string lut(128)*32;string src*50000000;string result*600000000;int i;beginmodule '+body+'endmodule'
def mbs(s):
 return module(''.join('lut(%d):="%s";'%(ord(c),sg(c)) for c in alphabet(s.raw))+'src:="'+s.raw.replace('"','"+chr(34)+"')+'";result:="$$$";for i:=1 to length(src) do result:=result+lut(ascii(substr(src,i,1)));endfor;lst_ini("Relay");lst_lin(result);lst_exi();')
def tri(i):return (tri(i//3) if i>=3 else '')+'#$%'[i%3]
def sg(c):return '($##(%%('+tri(ord(c)-1)+')))'
def mod(a):return 'MODULE Relay;VAR a:ARRAY [1..50000000] OF CHAR;i:INTEGER;BEGIN '+a+' END Relay.\n'
def alma(s):
 raw=s.raw
 chars=alphabet(raw)
 free=iter(c for c in map(chr,range(33,127)) if c not in chars and c not in '()~|/$"@\\\'')
 table={c:(next(free) if c in '()~|/$"@\\\'' else c) for c in chars}
 return mod("a:='"+''.join(table.get(c,c) for c in raw)+"@';i:=1;WHILE a[i]<>'@' DO IF "+" ELSIF ".join("a[i]='"+table[c]+"' THEN WRITE('"+f(c)+"')" for c in chars)+" END;i:=i+1 END;WRITE('@')")
wrap=dict(alma07=alma,sigil07=lambda s:encode(s,sg,'$$$'),mbs07=mbs,foldy07=lambda s:encode(s,f,end='@'),orca07=orca,hilltop07=hilltop,quine07=lambda s:encode(s,q))
def dyn(d,name):
 fn={'sigil07':sg,'foldy07':f,'hilltop07':q,'quine07':q}.get(name)
 return d.translate({ord(c):fn(c) for c in digits}) if fn else d
labels={
'alma07':['Alma-0','Imperative assignment, character arrays, arithmetic and WHILE dispatch subset / CPython WASI'],
'foldy07':['Foldy','Forward single-row stack and conditional skip subset / WASI C'],
'mbs07':['MBS','Varkon geometry modules, list and indexed string reduction subset / CPython WASI'],
'sigil07':['Sigil','Recursive expressions, stack and queue subset / WASI C'],
'orca07':['orca-lang','Orca REBOL family foreach, select and output subset / CPython WASI'],
'hilltop07':['Hilltop','Declarative text object, concatenation and visibility subset / CPython WASI'],
'quine07':['Q U I N E','Finite arithmetic and conditional output subset / WASI C']}
refs={'alma07':'www.klomp.org/vinny/P9712.pdf','mbs07':'github.com/starseeker/varkon/tree/d775659e7e42c2e1deb0e3be6094494f637dbf2a/sources/MAN/src/MBS','hilltop07':'hilltop-lang.org/wp-content/uploads/2019/08/programming-with-hilltop.pdf','orca07':'sourceforge.net/p/urlan/code/580/tree/trunk/orca/tests/working/','sigil07':'esolangs.org/w/index.php?title=Sigil&oldid=50187','foldy07':'esolangs.org/w/index.php?title=Foldy&oldid=170365','quine07':'esolangs.org/w/index.php?title=Q_U_I_N_E&oldid=190924'}
def listing(x):return module('lst_ini("Title");lst_lin('+x+');lst_exi();')
tests={
'alma07':[(mod("i:=6*7;WRITE(i)"),'42'),(mod("a:='ok';i:=1;WRITE(a[i+1])"),'k'),(mod("WRITE('X','Y')"),'XY')],
'mbs07':[(listing('chr(60+5)'),'A'),(listing('substr("hello",2,3)'),'ell'),(listing('chr(ascii("C")+1)+"!"'),'D!')],
'foldy07':[('67*.@','42'),('88*1+!@','A'),('5&+.@','10'),('1$9.@','1')],
'sigil07':[('$#%(#(%%($))(%%(%)))','5'),('$##(%%(%$#$))','A'),('$$$(%(%%($)))($#%($#))','2'),('$$$($$(%%(%)))($#%($%))','3')],
'orca07':[('REBOL [] print rejoin ["ab" "cd"]','abcd\n'),('REBOL [] foreach v "cab" [prin v] prin v','cabb'),('REBOL [] prin select [#"a" "hello" #"b" "world"] #"b"','world')],
'hilltop07':[(hilltop('Hello!'),'Hello!'),(hilltop('Hi')+'\n    :boolVisible = No\n  .txtDisplay\n    :txtValue = .txtResult + !','Hi!'),(hilltop('A + B + C'),'ABC')],
'quine07':[('uuen,','16'),('u:01).:q)','01'),('uuueeeeuueuuee,','408'),('ueeeeee u!'.replace(' ',''),'A')]}
negative=dict(alma07=mod('z:=1'),mbs07=module('foo:=2;'),foldy07='+@',sigil07='%%(',orca07='REBOL [] unknown',hilltop07='appFoo\n.txtOne\n:bad = 2',quine07='u:')
def register(reg):
 for k in labels:
  if k in ('sigil07','foldy07','quine07'):reg(k,'spr52007a',[k],tests[k],refs[k])
  else:reg(k,'python',['-B','/tools/spr52007a/run.py',k],tests[k],refs[k])
