# SPDX-License-Identifier: 0BSD
import json,string
from collections import Counter
from functools import partial
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
plans=[
 (2,'pocket','cobold21','jexl'),

 (4,'locrian','foldercode','charon'),
 (4,'eighth','stupidstack','tiger'),
 (22,'cascade','harsh21','wqbro'),
 (22,'tsk','smotslang','nanoscript'),
 (22,'lsxlang','reflecto','kiniro'),
 (22,'logos','theesolang','seira')]
class Frame(str):pass
def word(i,k):
 if k=='harsh21':return 'o'+''.join('d'+'a'*(b=='1') for b in bin(i)[2:])+'c'
 if k=='cobold21':return 'Yap? '+str(i)+' '
 if k=='theesolang':return '$'+str(i)+' '
 if k=='foldercode':return 'TXTPRN '+str(i)+'\n'
 if k=='smotslang':return 'crumble ^'+str(i)+' retry '
 if k=='reflecto':return '0'+''.join('2*'+'1+'*(b=='1') for b in bin(i)[2:])+'@'
 raise ValueError(k)
def table(t,k):return t.translate({ord(c):word(ord(c),k) for c in set(t)})
def parts(k,s):
 chars=sorted(set(s.replace(D,'')+abc))
 if k=='cobold21':
  def fn(n):
   v='yipyip '+('yip! ' if n<10 else 'Yap '*(n//10-1))+'yapyip '*(n%10)
   return 'Yip? '+str(n)+' '+v+'Yip Yap! '
  return 'yip yap '+'yapyip '*9+'yipyap ','Yap! '+''.join(fn(ord(c)) for c in chars)+'\n'
 if k=='theesolang':
  def init(i):return ''.join(f'{i}~{i}~{i} '+(f'+{i} ' if b=='1' else '') for b in bin(i)[2:])
  return '% ₯ '+''.join(init(ord(c)) for c in chars),'!\n'
 return {'harsh21':('','e\n'),'foldercode':('',''),'smotslang':('reload ','smots5\n'),'reflecto':('','E\n')}[k]
def source(k,s):
 if k=='stupidstack':return '.print('+json.dumps(s)+')\n'
 if k=='cobold21':s=s.encode().decode('latin1')
 assert k=='theesolang' or all(ord(c)<65536 for c in s)
 a,b=parts(k,s)
 t=Frame(a+D.join(table(x,k) for x in s.split(D))+b)
 t.raw=s;t.a=a;t.b=b
 return t
def compact(k,t,q):
 # Use a disjoint alphabet for input symbols and generated instructions.
 allowed=string.ascii_letters+string.digits+'_.-+'
 alphabet=set(''.join(word(i,k) for i in range(128)))
 safe=[c for c in allowed if c not in alphabet and c not in abc+'AZ']
 symbols=Counter(t.raw.replace(D,'')+abc)
 keys={c:c for c in abc if c not in alphabet}
 pool=iter([lead+c for lead in ('','|','!',';',':') for c in safe])
 for c in sorted(symbols,key=lambda c:(-symbols[c],c)):
  if c not in keys:keys[c]=next(pool)
 def lit(s):return q+s+q
 cmd=lit(D.join(x.translate(str.maketrans(keys)) for x in t.raw.split(D)))
 def repl(a,b):return '.split('+lit(a)+').join('+lit(b)+')'
 for c in abc:
  if c in alphabet:cmd+=repl(c,keys[c])
 for c,j in sorted(keys.items(),key=lambda kv:(-len(kv[1]),symbols[kv[0]])):cmd+=repl(j,word(ord(c),k))
 if k=='foldercode':
  expr,*rules=cmd.split('.split(')
  for r in rules:
   a,b=r[:-1].split(').join(')
   expr='string:replace('+expr+','+a+','+b+')'
  return expr
 return (lit(t.a)+'+' if t.a else '')+cmd+'+'+lit(t.b[:-1])
def emit(host,k,t):
 if k=='cobold21':
  expr=compact(k,t,"'").replace('.split(','.replace(').replace(').join(',',')
  return "print("+expr+") \n"
 if k=='harsh21':return 'console.log('+compact(k,t,'"')+')\n'
 if k=='theesolang':return 'emit ≔ console.log('+compact(k,t,"'")+')\n'
 if k=='foldercode':
  return compact(k,t,'"')
 if k=='smotslang':
  expr=compact(k,t,"'").replace('^',r"\x5e")
  return "__external_var('console').log("+expr+");\n"
 if k=='reflecto':
  return "component Relay { render { return "+compact(k,t,"'")+"; } } console.log(Relay());\n"
 raise ValueError(k)
wrap={k:partial(source,k) for i,h,k,z in plans}
hosts={h:partial(emit,h,k) for i,h,k,z in plans if k!='stupidstack'}
specs={
'cobold21':('COBOLD','Hold register, byte tape, calls and returns',130461,[('yip yap yapyip yipyap Yap Yap Yip!','4'),('yip yap Yap? 7 Yip! Yap! Yip? 7 yapyip yapyip Yap!','3'),('yip yap yapyip yipyap yip yap yipyip Yip!','2')],'yip yap yap'),
'foldercode':('FolderCode','Ordered virtual command folders with storage slots and arithmetic',175156,[('SET 2 6\nMUL 2 7\nPRN GET 2','42'),('SET 0 100\nSUB 0 35\nTXTPRN GET 0','A'),('SET 1 137\nMOD 1 10\nADD 1 5\nPRN GET 1','12')],'SET 100 1'),
'stupidstack':('StupidStackLanguage','Numeric stack, swaps, arithmetic and online print macro',181078,[('aviiavimx','42'),('aivqdxlx','56'),('avavaiyrx','0'),('.print("AB")','AB')],'x'),
'harsh21':('HARSH','Accumulator, stack, character and numerical output',90375,[('aaadddn','24'),('aauaaopn','2'),('aaaddaddac','5'),('aaaazopn','4')],'p'),
'smotslang':('Smotslang','Memory cells, markers, conditional jumps and character modes',161034,[('debug crumble ^3 jump ^1 retry fall spring ^1','321'),("reload crumble 'A wind ^3 dash ^3 climb run",'B\n'),('debug crumble ^41 climb retry smots5','42')],'spring ^7 crumble ^1 spring ^99'),
'reflecto':('Reflecto','Stack, scalar arithmetic, single-row movement and register',154391,[('67*#E','42'),('88*1+@E','A'),('5&~d+#E','10'),('0!91#E','1')],'@E'),
'theesolang':('The esolang','Integer registers, copying, conditional sums and jumps',193673,[('+0 0=1 0~1~2 $2 !','20'),('% +1 1^0^5 +1 $1 !','1'),('-0 -0 $0 !','7')],'$abc')}
labels={k:[n,d+' subset / C WASI'] for k,(n,d,r,t,b) in specs.items()}
def register(reg):
 for k,(name,desc,revision,tests,bad) in specs.items():
  reg(k,'spr52021a',[k],tests,'esolangs.org/w/index.php?title='+name.replace(' ','_')+'&oldid='+str(revision))
