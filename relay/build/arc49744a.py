import json
def scratch(s):
 assert ',' not in s and not s.startswith('p')
 return 'c1,e'+s+',o,'
def masm(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and ';' not in s
 return 'ECHO '+s+'END\n'
def data(s):
 assert s.split()==[s]
 return 'OUTPUT $3 N\n'+s+' N N\n'
def io(s):
 assert s.isascii() and not any(c in s for c in '\t\r')
 return json.dumps(s).replace(' ',r'\x20')
def it(s):
 assert 'QqqQ' not in s
 return 'GGQqqQGGQqqQ'+s.replace('\\','\\\\').replace('/','\\/').replace('G','\\G')
wrap={'fscratch44':scratch,'masm44':masm,'datacoms44':data,'iogii44':io,'itflab44':it}
labels={
 'fscratch44':['Fscratch','128 items, indirect addressing, integer operations and strings / Python WASI'],
 'masm44':['Microsoft Macro Assembler','MASM compile-time directives, constant expressions and repetition / Python WASI'],
 'datacoms44':['DataComs','Flat indexed three-word command memory with writes and execution / Python WASI'],
 'iogii44':['Iogii','Scalar postfix, duplication and character list literals / Python WASI'],
 'itflab44':['Itflabtijtslwi','Escaped string rewriting including GG input and EOF / Python WASI']}
controls={
 'fscratch44':[('c1,e6,m7,o,','42'),('c1,e2,c2,e15,cp1,sp1,o,','13'),('c5,eblue,c2,ep5,o,','blue')],
 'masm44':[('N EQU 2 + 1\nREPEAT N\nECHO yes\nENDM\nEND','yes\nyes\nyes\n'),('IF 7 LT 3\nECHO impossible\nENDIF\nECHO ok\nEND','ok\n'),('A EQU 7 * 6\nIF A EQ 42\nECHO correct\nENDIF\nEND','correct\n')],
 'datacoms44':[('OUTPUT $3 N HI N N','HI'),('WRITE $3 OUTPUT NOOP $6 N red N N','red'),('WRITE $4 $7 OUTPUT $6 N old new N','new')],
 'iogii44':[('3 2 1+*','9'),('7: *','49'),('"abc" head','a'),('2 3-','-1')],
 'itflab44':[('/aa/b/aaaa','bb'),('GGxyzGGxyzyesxyz','yes'),('/red/r//r/blue/red','blue'),(r'a\/b\GG','a/bGG')]}
negative={'fscratch44':'c129,e0,','masm44':'REPEAT 3\nECHO test','datacoms44':'OUTPUT $9 N','iogii44':'5 +','itflab44':'GGend'}
refs={'masm44':'learn.microsoft.com/en-us/cpp/assembler/masm/echo?view=msvc-170','iogii44':'golfscript.com/iogii/docs.html'}
def register(reg):
 for k,(name,_) in labels.items():
  ref=refs.get(k)
  if not ref:ref='esolangs.org/w/index.php?title='+name+'&oldid='+{'fscratch44':'75801','itflab44':'51378','datacoms44':'130299'}[k]
  reg(k,'python',['-B','/tools/arc49744a/main.py',k],controls[k],ref)
