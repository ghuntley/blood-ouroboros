import json,re
D='__INSERT_TABLE__'
class Source(str):pass
def table(s,k):
 return s.translate({i:('MOV R0, %d\n' if k=='zowie28' else '..............%d_')%i for i in range(128)})
def number(s,k):
 assert s.isascii() and '\0' not in s
 y=Source(D.join(table(v,k) for v in s.split(D))+('............\n' if k=='dotter28' else ''))
 y.data=s
 return y
def dots(s):return number(s,'dotter28')
def zowie(s):return number(s,'zowie28')
def ya(s):
 if isinstance(s,Source):
  return '@Relay\nFor `Char[] \\eye = '+json.dumps(s.data)+'; eye\n\t@Std/StdIO/Print(; "..............%d_"; *eye++)\n@Std/StdIO/Print(; "............\\n")\n'
 return '@Relay\n@Std/StdIO/Print(; "%s"; '+json.dumps(s)+')\n'
def luck(s):
 if isinstance(s,Source):
  return 'import "stdio.h";;\nimport "string.h";;\nlet data:string = '+json.dumps(s.data)+';;\nlet p:char* = cstring(data);;\nfor i in range(0,strlen(p)) do (printf("MOV R0, %d\\n":char*,p[i] as int))\n'
 return 'import "stdio.h";;\nprintf("%s":char*,cstring('+json.dumps(s)+'))\n'
def q(s):
 return ''.join(('[x]!{'+v+'}$' if v in ('[',']') else '['+v+']$') for v in re.split(r'([\[\]])',s) if v)
def furor(s):return '.'+json.dumps(s)+'\n'
wrap=dict(furor28=furor,qust28=q,luck28=luck,zowie28=zowie,ya28=ya,dotter28=dots)
labels={k:[n,d+' subset / Python WASI'] for k,n,d in zip(wrap,['Furor','?Q?','Luck','ZOWIE','Ya','Dotter'],['Reverse Polish stack arithmetic and typed output','String mutation and looping','Typed bindings, range loops and stdio','MOV with memory-mapped ALU and output','Module, spacing-sensitive arithmetic and array traversal','Character deque and forward/reverse output'])}
bad=dict(furor28='2 + print',qust28='[a$',luck28='let s:string = 42;;',zowie28='MOV R4, -1',ya28='@Test\n@Std/StdIO/Print(; "%d"; x)',dotter28='.........')
def register(reg):
 def r(k,url,tests):reg(k,'python',['-B','/tools/ivy50628a.py',k],tests,url)
 rc='rosettacode.org/wiki/'
 es='esolangs.org/w/index.php?title='
 r('furor28',rc+'A%2BB?oldid=423486',[('#g 12 30 + printnl','42\n'),('2 3 + 4 + print','9'),('5 sto n @n @n + print end','10'),('."abc" 7 8 + print ."!\\n"','abc15!\n')])
 r('qust28',es+'%3FQ%3F&oldid=154138',[('[hello]@$','olleh'),('[A]`{B}!$','AA'),('[(]~$','()'),('#[ab]$!*','aba')])
 r('luck28',rc+'FizzBuzz?oldid=423503',[('for i in range(1,4) do (print(i))','1\n2\n3\n'),('let x:int = 13;; print(x%5)','3\n'),('import "stdio.h";; let v:string = "ok";; puts(cstring(v))','ok\n')])
 r('zowie28','github.com/catseye/ZOWIE/blob/master/README.md',[('MOV R8, 62\nMOV R4, R3\nMOV R0, R8','A'),('MOV R8, 12\nMOV R6, 7\nMOV R5, 2\nMOV R0, R8','R'),('MOV R11, 13\nMOV R13, 90\nMOV R0, R[R11]','Z')])
 r('ya28',rc+'Balanced_brackets?oldid=423263',[('@Example\n@Std/StdIO/Print(; "%d"; 1+2 * 3)','9'),('@Trial\n`Int \\x = 6\n@Std/StdIO/Print(; "%d"; x*7)','42'),('@Scan\nFor `Char[] \\a = "AB"; a\n\t@Std/StdIO/Print(; "%d "; *a++)','65 66 ')])
 r('dotter28',es+'Dotter&oldid=85202',[('..............65_.............66_............','BA'),('..............80_..............81_...........','QP'),('..............67_..............65_........._............','C')])
