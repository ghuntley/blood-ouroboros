D='__INSERT_TABLE__'
class Encoded(str):pass
def convert(s,n):
 fmt='U+0/0/{}\n' if n=='cal58' else 'psh 0,0,{}\ncnt 0,0,ch\n'
 return s.translate({ord(c):fmt.format(ord(c)) for c in set(s)})
def mark(s,n):
 x=Encoded(D.join(convert(a,n) for a in s.split(D)))
 x.raw=s
 return x
def prodel(s):
 assert '[' not in s and '」' not in s and s.endswith('\n')
 return '※コンソール\n'+'\n'.join('「'+a+'」を出力する' for a in s[:-1].split('\n'))+'\n'
def dbl(s):
 args=s.replace('"','",34,"').replace('\n','",10,"')
 return 'PROC\nOPEN (1,O,\'TT:\')\nDISPLAY (1,"'+args+'")\nCLOSE 1\nEND\n'
def hell(s):
 import json
 return 'io.write('+json.dumps(s).replace('#',r'\035')+')\n'
def masl(s):return mark(s,'masl58')
def cal(s):
 body=ascii(s.raw).replace('"',r'\x22')
 return mark("for c in "+body+": print('psh 0,0,'+str(ord(c))+'\\ncnt 0,0,ch')",'cal58')
def arsm(s):
 assert s.raw.isascii() and '"' not in s.raw
 return 'str "'+s.raw+'" 0\nmov abx 0\n.loop\nchr 85\nchr 43\nchr 48\nchr 47\nchr 48\nchr 47\nout #[abx]\nchr 10\ninc abx\ncne #[abx] 0\ncjm :loop\nhlt 0\n'
wrap=dict(hashhell58=hell,arsm58=arsm,cal58=cal,masl58=masl,dbl58=dbl,prodel58=prodel)
refs={
'arsm58':('Arsm','Register arithmetic, byte memory and branch loops','esolangs.org/w/index.php?title=Arsm&oldid=84640'),
'cal58':('🗓Lang','Date compiler with restricted Python expressions and loops','esolangs.org/w/index.php?title=%F0%9F%97%93Lang&oldid=206059'),
'masl58':('MASL','Matto register bank, addition, branch and console','esolangs.org/w/index.php?title=MASL&oldid=102871'),
'hashhell58':('HashHell','Table identity, indexing, assignment, loops and io.write','esolangs.org/w/index.php?title=HashHell&oldid=72403'),
'dbl58':('DBL','DBL 4 terminal channel and integer expressions','rosettacode.org/wiki/Hello_world/Text?oldid=423581#DBL'),
'prodel58':('prodel','Japanese console, assignment, interpolation and arithmetic','produ.irelang.jp/blog/2023/10/3824/')}
labels={n:[t,x+' / CPython WASI'] for n,(t,x,r) in refs.items()}
def grid(s):return convert(s,'cal58')
def d(s):return "PROC\nOPEN (1,O,'TT:')\n"+s+"\nCLOSE 1\nEND"
def j(s):return '※コンソール\n'+s
controls={
'arsm58':[('mov ax 4\nmul ax 9\nout ax','36'),('str "Z!" 0\nmov ax 1\nchr #[ax]','!'),('mov bx 3\n.run\nout bx\ndec bx\ncne bx 0\ncjm :run','321')],
'cal58':[(grid('print(3+7)'),'10\n'),(grid("for c in 'az': print(ord(c))"),'97\n122\n'),(grid("print('K')").replace('U+0/0/75','U+3/2/70 # K'),'K\n')],
'masl58':[('psh 0,0,0x43\ncnt 0,0,ch','C'),('psh 0,0,3\npsh 0,1,4\nadr 0,2,0,0,0,1\ncnt 0,2,nm','7'),('psh 0,0,0\npsh 0,1,1\npsh 0,2,3\nadr 0,0,0,0,0,1\ncnt 0,0,nm\njmr 4,0,0,0,2,<','123')],
'hashhell58':[('_G[_G] = {}\nwhile _G[_G] do\nio.write("yes")\n_G[_G] = _G[{}]\nend','yes'),('while _G[{}] do\nio.write("no")\nend\nio.write("ok")','ok'),('_G[_G] = {}\n_G[_G][_G] = _G\nwhile _G[_G][_G] do\nio.write([=[a]=])\n_G[_G] = {}\nend','a')],
'dbl58':[(d('DISPLAY (1,"Hi",33)'),'Hi!'),(d('WRITES (1,"ok")'),'ok\n'),(d('DISPLAY (1,60+5,10)'), 'A\n')],
'prodel58':[(j('「猫」を出力する'),'猫\n'),(j('A=7*6\n「[A]」を出力する'),'42\n'),(j('A=8\nA+2をコンソールへ表示する'),'10')]}
negative=dict(arsm58='mov no 1',cal58='U+2/0',masl58='cnt 4,0,ch',hashhell58='_G = {}',dbl58='PROC\nDISPLAY (1,"a")\nEND',prodel58=j('「[unset]」を出力する'))
def register(reg):
 for n,(_,_,ref) in refs.items():reg(n,'python',['-B','/tools/ivy50658a/'+n+'.py'],controls[n],ref)
