D='__INSERT_TABLE__'
digits='0123456789abcdefX'
def digit(x):
 ops=[8,1]
 for b in bin(x)[3:]:
  ops.extend([6,5,2])
  if b=='1':ops.extend([1,2])
 ops.append(8)
 return ''.join(str((y-x)%10) for x,y in zip(ops,ops[1:]))
maps={'fp48':{i:digit(i) for i in range(1,128)},'pdas48':{i:('_' if i==10 else '"'+chr(i))+'.' for i in range(128)}}
def table(s,k):return s.translate(maps['fp48' if k=='abal48' else k])
def fp(s):
 assert s.isascii() and not s.startswith(D) and '\0' not in s
 return '1'+D.join(table(x,'fp48') for x in s.split(D))[1:]+'\n'
def pro(s):
 a,b=s.split(D)
 lines=["$S = '"+D+"'"]
 for c,h in zip(digits,'GHIJKLMNOPQRSTUVW'):lines.append(f"$S = CHANGE($S,'{c}','{h}')")
 for c,h in zip(digits,'GHIJKLMNOPQRSTUVW'):lines.append(f"$S = CHANGE($S,'{h}','{digit(ord(c))}')")
 if len(a)+len(b)>20000:
  from collections import Counter
  import re
  text=a+b
  words=sorted((digit(i) for i in range(1,128)),key=len,reverse=True)
  freq=Counter(re.findall('|'.join(words),text))
  changes=[]
  for h,(word,count) in zip('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz',freq.most_common()):
   if count*(len(word)-1)<len(word)+35:break
   if h in (a[:9]+b[-1:]):continue
   text=text.replace(word,h)
   changes.append(f"$T = CHANGE($T,'{h}','{word}')")
  before=f"SUBSTR($T,1,{len(a)})"
  after=f"SUBSTR($T,{len(a)+1},{len(a)+len(b)})"
  lines+=["$T = '"+text+"'"]+changes
  assignment=f"$S = {before} + $S + {after}"
 else:
  assignment=f"$S = '{a}' + $S + '{b}'"
 lines += [assignment,"#K = 1","WHILE #K < LEN($S) + 1","UMSG(SUBSTR($S,#K,#K + 79))","#K = #K + 80","ENDWHILE"]
 return '\n'.join(lines)
def pda(s):return D.join(table(x,'pdas48') for x in s.split(D))
def tcl(s):return '[binary format H* {'+s.encode().hex()+'}]'
sphere='in ball.s sph 0 0 0 1\n'
def cad(s):
 a,b=s.split(D)
 m=' '.join(c+' {'+table(c,'pdas48')+'}' for c in digits)
 return sphere+'attr set ball.s text {'+D+'}\nputs -nonewline '+tcl(a)+'\nputs -nonewline [string map '+tcl(m)+' [attr get ball.s text]]\nputs -nonewline '+tcl(b)
def abal(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return 'print=1:"'+s[:-1]+'"'
wrap={'fp48':fp,'proiv48':pro,'pdas48':pda,'mged48':cad,'abal48':abal}
titles=['FuckPutin','PROIV','PDAsephone','Brlcad','ABAL']
links=['esolangs.org/w/index.php?title=FuckPutin&oldid=96951','support.proiv.com/V12_Help/desktop/logicguide/logic_commands/while_endwhile.htm','esolangs.org/w/index.php?title=PDAsephone&oldid=147801','www.brlcad.org/docs/html/articles/mged.html','www.obsidianstats.com/plugins/abal-lang']
labels={k:[n,'Independent '+d+' / '+('C' if k=='fp48' else 'CPython')+' WASI'] for k,n,d in zip(wrap,titles,['relative opcode two-stack machine','logic expression and message interpreter','pushdown automata and character stacks','MGED sphere and object attribute commands','integer declarations and conditional printing'])}
tests={
'fp48':[('1597497497497497497916','A'),('1a016','\x02'),('134','\x00'),(fp('ok'),'ok')],
'proiv48':[("UMSG(CONV(6 * 7))","42"),("$A = CHANGE('hello','l','r')\nUMSG($A)","herro"),("#N = 1\nWHILE #N < 4\nUMSG(CONV(#N))\n#N = #N + 1\nENDWHILE","123"),("UMSG(SUBSTR('ABCD',2,3))","BC")],
'pdas48':[('"A:..','AA'),('"x"y/..','xy'),('@"Z"A"0_"0"i%"i!^.','A'),('@;^.', '\n')],
'mged48':[(sphere+'attr set ball.s text {red}\nattr append ball.s text {fish}\nputs [attr get ball.s text]','redfish\n'),(sphere+'attr set ball.s a blue\nputs -nonewline [string map {b g} [attr get ball.s a]]','glue'),('in s sph 1 2 3 4\nattr set s a one b two\nputs [attr get s b]','two\n')],
'abal48':[('dcl a%\na = 6 * 7\nif a = 42\nprint=1:"Yes"\nendif','Yes\n'),('dcl m%\nif m = 1\nprint=1:"Bad"\nendif',''),('; demo\nprint=1:"Hello, World!"','Hello, World!\n')]}
negative=dict(zip(wrap,['2',"UMSG(1)",'.','in x sph 0 0 0 -1','if 1 = 2']))
def register(reg):
 for k,r in zip(wrap,links):
  v,a=('arc53848a',[k]) if k=='fp48' else ('python',['-B','/tools/arc53848a/'+k+'.py'])
  reg(k,v,a,tests[k],r)
