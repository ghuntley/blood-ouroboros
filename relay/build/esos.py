def irc(s):
 return '00:00:00 -!- N has joined. (ok)\n00:00:01 -!- N has quit. ('+s+')\n00:00:02 <Z> K'
def qb(s):
 assert s.endswith('\n')
 return 'Q x = "'+s[:-1]+'"\n\'out = x\n'
wrap={'eval':lambda s:'"'+s.replace('"','`')+'".','artppeice':irc,'q_bal':qb,'sonata':lambda s:'->'+s,'creativescript_v2':lambda s:'say! '+s}
rows=[
('eval','Eval',('"abc".0++.','abc2'),('"aa`b".','aa"b')),
('sonata','Sonata',('->Hello','Hello'),('->abc\na_b->_bA','bcA')),
('artppeice','Artppeice',(irc('abc'),'abc'),('00:00:00 -!- N has joined. (ab cd)\n00:00:01 -!- N has quit.\n00:00:02 <N> x','ab cd')),
('creativescript_v2','CreativeScript v2',('set! n 2\nset! a 21\nmul! n a n\nout! n','42'),('say! hello','hello')),
('q_bal','Q-BAL',(qb('hi\n'),'hi\n'),("65 -> 'out",'A'))]
labels={n:[name,'bangyen/esolangs'] for n,name,*_ in rows}
def register(reg):
 for n,name,a,b in rows:reg(n,'python',['-B','/tools/esohost/main.py',n],[a,b],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/'+n)
import re
def qs(s):
 def part(x):
  if x[0] in ' \t\n\r':return '@@[Whitespace] %%Obtain '+'%%Tail '*(' \t\n\r'.index(x))+'%%Head %%Printtoconsole'
  return '@@'+x+' %%Printtoconsole'
 return ' '.join(map(part,re.findall(r'[^ \t\r\n]+|[ \t\r\n]',s)))+'\n'
wrap['quassaunt']=qs
wrap['trml']=lambda s:'QQQ;{;QQQ:{;$QQQ'+s[1:]
rows.extend([('quassaunt','Quassaunt',(qs('hi x'),'hi x'),('@@ab @@c %%Concatenate %%Printtoconsole','abc')),('trml','Trml',('a;b;a:b;$aaa','bbb'),('a;b;a:b;$a(c)','b(c)'))])
labels.update({n:[name,'bangyen/esolangs'] for n,name,*_ in rows})
def queue_string(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and chr(96) not in s
 a,*rest=s[:-1].split('"')
 code=['Q x = "'+a+'"','Q y']
 for piece in rest:
  code.append('34 -> x')
  if piece:code += ['y = "'+piece+'"','$y -> x']
 return '\n'.join(code+["'out = x"])+'\n'
wrap['q_bal']=queue_string
def three(s):
 assert ']' not in s
 return '['+s+']'
wrap['three_x']=three
rows.append(('three_x','3x',('333x!','0'),('[abc]3!','abc3')))
labels['three_x']=['3x','bangyen/esolangs']
