D='__INSERT_TABLE__'
class Framed(str):pass
def macro(body):return '@export macro Main(): void { '+body+' }'
def say(s):return "Print('"+s.replace('\\','\\\\').replace("'","\\'")+"');"
def tq(s):
 assert s.endswith('\n') and s.isascii()
 return macro(''.join(say(x) for x in s[:-1].split('\n')))
_compiled_lead=None
def fixed_lead():
 if _compiled_lead is not None:return _compiled_lead
 # Fishing's data row starts under the variable-width end of the dock.
 # Recompute its static lead from the active group for the host size/hash oracle.
 import blocks
 from pathlib import Path
 group=next(g for _,g in blocks.order(True) if 'bamboo' in g.split()).split()
 names=group[group.index('bamboo'):]
 s=(Path(blocks.__file__).parent/'anchors'/(names[-1]+'.in')).read_text()
 for k in reversed(names[:-1]):s=blocks.wrap[k](s)
 return tq(s).split(D)[0]
def pack(s):
 return s.translate({i:'\0\1'+chr(i)+'\2\1' for i in range(128)})
def binary(s):
 assert s.isascii() and s.count(D)==1
 q=Framed(D.join(map(pack,s.split(D))))
 q.original=s
 return q
def fishing(s):
 global _compiled_lead
 a,b=s.split(D)
 _compiled_lead=s.original.split(D)[0]
 assert a==pack(s.original.split(D)[0]) and not set('`\n\r')&set(s)
 q=Framed('v+'+'C'*(len(a+b)+3)+D+b+'`P')
 q.original=s.original
 return q
def literal(s):return '!'+''.join('_'+bin(ord(c))[2:]+'y' for c in s)
def load(s):
 import re
 return '\n'.join('!_'+bin(ord(t))[2:]+'S' if t in ('{','}','/') else '"'+t for t in re.findall(r'[{}/]|[^{}/]+',s)[::-1])
def afth(s):
 assert '\n' not in s.original and '\r' not in s.original
 return '\n'.join([':CC sT_1000011yyyyy.K_j',':RB tS:K_j',':BY _y_1ysy_10y_1y.K_j',literal('v+CCC'),load(s.original),'CC','RB',literal('\n  `'),'BY',literal('`P'),''])
def expand(d,k):
 if k=='fishing':return 'C'*(5*len(d))+'\n  `'+pack(fixed_lead()+d)
 if k=='byte255':return pack(d)
 return d
wrap={'afth':afth,'fishing':fishing,'byte255':binary,'v8torque':tq}
labels={k:[name,help+' / CPython WASI'] for k,name,help in zip(wrap,['Afth','Fishing','255','v8torque'],['Afth word definitions, bit arithmetic, stack transfers, conditional jumps','Fishing horizontal dock, variable cast length, fish and cell operations','255 binary instruction interpreter with stack and mark jumps','V8 Torque exported console macro and finite constexpr arithmetic'])}
def deck(t):return 'v+'+'C'*len(t)+'\n  '+t
tests={'afth':[(':OUT sy.K_j\n"ABC\nOUT\n','ABC'),('!_110S_111Ls*Y\n','42'),(':TW sSS\n"Y\nTW !sysy\n','YY')],
'fishing':[(deck('`abc`rP'),'cba'),(deck('`A`{`B`}aN'),'AB\n'),(deck('`dog`E`cat`P'),'cat')],
'byte255':[('\0\2BA\2\2','AB'),('\0\2\6\7\7\2\10\1','42'),('\0\1Q\6\2\2','QQ'),('\0\3abc\1\2\3','abc')],
'v8torque':[(macro("if constexpr (6 * 7 == 42) { Print('Yes'); }"),'Yes\n'),(macro("if constexpr (1 + 1 == 3) { Print('X'); } Print('OK');"),'OK\n'),(tq("Hi\nBye\n"),"Hi\nBye\n")]}
bad={'afth':'!sy','fishing':deck('}'),'byte255':'\0\4A','v8torque':macro("Print('oops')")}
refs=['github.com/lykaina/afth/wiki/Afth-Examples/46882e7537479d1ed54c34876b4716850f496cb4','esolangs.org/w/index.php?title=Fishing&oldid=66235','esolangs.org/w/index.php?title=255&oldid=94715','v8.dev/docs/torque']
def register(reg):
 for k,r in zip(wrap,refs):reg(k,'python',['-B','/tools/spr52020a.py',k],tests[k],r)
