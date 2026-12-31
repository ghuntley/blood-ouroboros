import functools
D='__INSERT_TABLE__'
class Program(str):pass
def quotes(x):return format(x,'08b').translate(str.maketrans('01','"\''))
def encode(s,k):
 if k=='qw58':return s.translate({i:quotes(i) for i in range(128)})
 if k=='symb58':return ''.join(':'+c for c in encode(s,'qw58'))
 raise KeyError(k)
def qw(s):
 assert s.isascii()
 p=Program(D.join(encode(t,'qw58') for t in s.split(D)));p.original=s;return p
def sym(p):
 s=p.original;q=Program(D.join(encode(t,'symb58') for t in s.split(D))+'!');q.original=s;return q
def sto(p):
 s=p.original
 chars='0123456789abcdefX'
 def key(c):
  n=ord(c)
  return c if c in chars else 'Z'+chr(71+n//16)+chr(71+n%16)
 def sub(t):return ''.join(map(key,t))
 source="'"+D.join(sub(t) for t in s.split(D))
 for c in sorted(set(s.replace(D,'')+chars)):
  v=''.join(':W' if bit=='0' else ':Y' for bit in format(ord(c),'08b'))
  source+=" '"+v+' x sg |'+key(c)+'| drop'
 return source+""" '" x sg |W| drop '' x sg |Y| drop msg 33 put\n"""
forms={'qw58','symb58'}
def nodal(s):
 assert s.endswith('\n') and s.count('\n')==1
 return '1.10 TYPE "'+s[:-1].replace('"','" \\34 "')+'" !\n'
def p4(s):
 import json
 assert s.endswith('\n') and s.count('\n')==1
 return 'control Runner() { apply { log_msg('+json.dumps(s[:-1])+'); } }\n'
wrap=dict(p458=p4,nodal58=nodal,stoical58=sto,symb58=sym,qw58=qw)
hosts={}
refs={
'p458':('P4','P4_16 control with bit<8> arithmetic and v1model log_msg','github.com/p4lang/p4c/blob/01eb23a2f1d1bca2c4501b90507a98002be7c1b4/p4include/v1model.p4#L698-L705'),
'nodal58':('NODAL','CERN numerical SET and TYPE','cds.cern.ch/record/1072697/files/CM-P00070584.pdf'),
'stoical58':('STOICAL','Postfix string substitutions, words and arithmetic','stoical.sourceforge.net/documentation.php.html'),
'symb58':('Symbols','Self-modifying instructions and byte output','esolangs.org/w/index.php?title=Symbols&oldid=161400'),
'qw58':('Qwote','Quote bytecode, output only','esolangs.org/w/index.php?title=Qwote&oldid=80567')}
labels={n:[t,x+' / CPython WASI'] for n,(t,x,r) in refs.items()}
def ctrl(s):return 'control Runner() { apply { '+s+' } }'
controls={
'p458':[(ctrl('log_msg("Hi");'),'Hi\n'),(ctrl('bit<8> x = 254; bit<8> y = x + 5; log_msg("{}", {y});'),'3\n'),(ctrl('bit<8> a = 9; bit<8> b = a * 7; log_msg("{}x7={}", {a,b});'),'9x7=63\n')],
'nodal58':[(r'1.10 TYPE "A" &2 "B" !','A  B\n'),('1.20 TYPE \\X\n1.10 SET X=61+5','B'),('1.10 SET N=32\n1.20 TYPE \\(2*N+1)','A')],
'stoical58':[("60 5 + put",'A'),("'abcba 'X x sg |b| drop msg",'aXcXa'),("'greet : 'Hi msg ; greet cr",'Hi\n')],
'symb58':[('+9A!','A'),('-;B!','B'),(':H:i:!','Hi!')],
'qw58':[('"\'"""""\'' ,'A'),('"\'""""\'"','B'),('" " \' " " " " \'','!')]}
negative=dict(p458=ctrl('bit<8> a = bad;'),nodal58='1.10 TYPE \\M',stoical58='drop',symb58=')',qw58='00000000')
def register(reg):
 for n,(_,_,ref) in refs.items():reg(n,'python',['-B','/tools/arc53858a/'+n+'.py'],controls[n],ref)
def axprogram(args):
 return "PROGRAM_NAME='Relay'\nDEFINE_START\n"+''.join('SEND_STRING 0,"'+x+'"\n' for x in args)+"DEFINE_PROGRAM\n"
def axcess(s):
 a,b=s.split(D)
 return axprogram([','.join([*(str(ord(c)) for c in a),"'"+D+"'",*(str(ord(c)) for c in b)])])
refs['axcess58']=('axcess','AMX startup and byte strings on diagnostic device 0','help.harmanpro.com/Documents/2312/553-DL1-Converting%20AXCESS%20to%20NetLinx.pdf#page=11')
labels['axcess58']=['axcess',refs['axcess58'][1]+' / CPython WASI']
controls['axcess58']=[(axprogram(['$40+1']),'A'),(axprogram(["'Bt',10","8*8"]),'Bt\n@'),(axprogram(["$7B-1,33"]),'z!')]
negative['axcess58']=axprogram(['BAD'])
wrap=dict(axcess58=axcess,**wrap)
def yerk(s):
 i=s.index('"');j=s.rindex('"')
 def nums(t):return ' '.join(str(ord(c))+' emit' for c in t)
 return ':class Printer :m send: '+nums(s[:i+1])+' ." '+s[i+1:j]+'" '+nums(s[j:])+' ;m ;class Printer job send: job'
refs['yerk58']=('Yerk','PCYerk object messages and single inheritance','www.forth.org/fd/FD-V13N5.pdf#page=7')
labels['yerk58']=['Yerk',refs['yerk58'][1]+' / CPython WASI']
controls['yerk58']=[(':class A :m x: 64 1 + emit ;m ;class A o x: o','A'),(':class A :m x: ." Hi" ;m ;class :class B <super A ;class B o x: o','Hi'),(':class A :m x: 40 2 * emit ;m ;class :class B <super A :m x: 81 emit ;m ;class A o B p x: o x: p','PQ')]
negative['yerk58']=':class A ;class A o missing: o'
wrap=dict(yerk58=yerk,**wrap)
