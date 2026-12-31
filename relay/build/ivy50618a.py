import json
D='__INSERT_TABLE__'
def zoea(s):
 assert s.endswith('\n')
 return 'program: relay\n  output: '+json.dumps(s[:-1])+'\n'
def ea(s):
 assert s.isascii() and '\0' not in s
 count=s.count(chr(34))
 return '>'+''.join(('"'+t+'"' if t else '')+('#22>' if i<count else '') for i,t in enumerate(s.split('"')))+'<[<]>[.>]\n'
def bbe(s):
 return 'func @main\n out '+json.dumps(s).replace('#',r'\#')+'\n return\n'
def oaa(s):
 assert s.endswith(chr(10))
 return '[&]{'+s[:-1].replace('}', '}PS"}"PS{')+'}PS CR '+chr(10)
top='[LOCOMOTIVE]\nstart at Display track 1\n[FIRST CLASS]\n[SECOND CLASS]\n'
bottom='{Display}\noperation: print string\ntrack 1: go to End track 1\n{End}\noperation: delete\n'
class Train(str):pass
labels_ascii={i:'a: '+str(i)+'\n' for i in range(128)}
def expand(s):return s.translate(labels_ascii)
def train(s):
 assert s.isascii()
 p=Train(top+D.join(map(expand,s.split(D)))+bottom);p.data=s;return p
def acl(s):
 if isinstance(s,Train):
  assert '$' not in s.data
  def display(v):return json.dumps(v).replace(chr(92)+'n','" . chr(10) . "')
  return 's='+display(s.data)+'\neval '+display(top[:-1])+'\nfor (i=1; i<=length(s); ++i) {\n eval "a: " . ord(substr(s,i,1)) output=>*\n}\neval '+display(bottom[:-1])+' output=>* \n'
 return 'eval '+json.dumps(s[:-1])+' \n'
wrap=dict(zoea18=zoea,eascript18=ea,bbe18=bbe,oasys18=oaa,acl18=acl,train18=train)
labels={
'acl18':['arbortext-command-language','ACL expression, display and character iteration subset / CPython WASI'],
'train18':['TRAIN!','Finite station network, FIFO and numeric passenger operations / CPython WASI'],
'bbe18':['Bbe doc downloadable','Bellbase 1.2 main routine, variables and branch subset / CPython WASI'],
'oasys18':['OASYS Assembler','Initialization, integer stack and PS display / CPython WASI'],
'eascript18':["EA Script, It's in the code.",'Byte tape, string mode, stack and loops / CPython WASI'],
'zoea18':['Zoea','Example-based scalar and finite array synthesis subset / CPython WASI']}
refs={'acl18':'support.ptc.com/help/arbortext/r8.2.1.0/en/editor/baggage/acl_reference.pdf','train18':'esolangs.org/w/index.php?title=TRAIN!&oldid=121688','bbe18':'esolangs.org/w/index.php?title=Bbe_doc_downloadable&oldid=108873','oasys18':'rosettacode.org/wiki/99_Bottles_of_Beer/Assembly?oldid=329494#OASYS_Assembler','eascript18':'esolangs.org/w/index.php?title=EA_Script,_It%27s_in_the_code.&oldid=202423','zoea18':'rosettacode.org/wiki/Hello_world/Text?oldid=423581#Zoea'}
pair=top.replace('Display','Add')+'a: 31\n'+top.replace('Display track 1','Add track 2')+'b: 34\n{Add}\noperation: add\ntrack 1: go to Display track 1\ntrack 2: go to End track 1\n'+bottom
controls={
'acl18':[('s="abc"\neval ord(substr(s,2,1))','98\n'),('eval 6*7','42\n'),('s="abc"\nfor (i=1; i<=length(s); ++i) {\n eval substr(s,i,1) . "!"\n}','a!\nb!\nc!\n')],
'train18':[(pair,'A'),(top+'p: 72\nq: 105\n'+bottom,'Hi'),(top.replace('Display','Rotate')+'p: 65\nq: 66\n{Rotate}\noperation: rotate\ntrack 1: go to Display track 1\n'+bottom,'BA')],
'bbe18':[('func @main\n int @n 5\n give &n 12\n out &n\n return','17'),('func @main\n int @n 8\n take &n 3\n beq &n 5 done\n out 0\n label @done\n out &n\n return','5'),('func @main\n string @s "a"\n set &s "ok"\n out &s\n return','ok')],
'eascript18':[('#21*.','B'),('>"olleH"<[.<]','Hello'),('#41{+ .}.','BA')],
'oasys18':[('[&]6 7 MUL PI CR','42\n'),('[&],#9>,#<DN PI','8'),('[&]"YES~"PS{ok}PS','YES\nok')],
'zoea18':[("program: sum\n  input: '7 11'\n  output: 18",'18\n'),('program: totals\n case: 1\n  input: [3,5]\n  output: [8,15]\n case: 2\n  input: [2,3,4]\n  output: [9,24]','[9,24]\n'),('program: join\n input: ["red","fox"]\n output: "red fox"','red fox\n')]}
bad={'acl18':'eval x','train18':top+'a: 75\n'+bottom.replace('Display}','Missing}'),'bbe18':'func @main\n out &unknown\n return','eascript18':'++[','oasys18':'[&]3 MUL','zoea18':'program: impossible\n input: [2,3]\n output: 777'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/ivy50618a/run.py',k],controls[k],refs[k])
