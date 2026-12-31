import json,re
def line(s):
 assert s.endswith('\n') and s.isascii()
 return s[:-1]
def manticore(s):return 'val _ = Print.printLn ('+json.dumps(line(s))+')\n'
def plexil(s):return 'Command print(...);\nPlan: { print('+json.dumps(s)+'); }\n'
def itoe(s):return 'ti msg '+json.dumps(line(s))+'\nado msg\n'
def galveston(s):
 assert not re.search(r'\[[A-Z0-9_]+\]|\{[A-Z0-9_]+\}|\(START\)',s)
 return '{NUL}{JMP}{START}\n[START]\n'+s.replace('\n','{LF}')+'{NUL}{NUL}\n'
def stopnot(s):
 body=line(s)
 assert '\n' not in body
 return 'POTS\nTNIRP ENIL '+body[::-1].replace('__ELBAT_TRESNI__','__INSERT_TABLE__')+'\nTRATS\n'
def literal(s):
 return '"'+s.replace('"','"\'"\'"')+'"'
def taql(s):
 if not s.startswith('POTS\n'):return 'CALC '+literal(line(s))+'\n'
 assert s.startswith('POTS\nTNIRP ENIL ') and s.endswith('\nTRATS\n')
 body=s[len('POTS\nTNIRP ENIL '):-7][::-1].replace('__ELBAT_TRESNI__','__INSERT_TABLE__')
 assert '~B' not in body and '~Q' not in body
 text=literal(body.replace(chr(92),'~B').replace(chr(34),'~Q'))
 for symbol,code in [('~B',92),('~Q',34)]:
  text='REPLACE('+text+', "'+symbol+'", '+chr(39)+chr(code)+chr(39)+')'
 return 'CALC ["POTS", "TNIRP ENIL " + SREVERSE('+text+'), "TRATS"]\n'
wrap=dict(manticore02=manticore,plexil02=plexil,itoe02=itoe,galveston02=galveston,taql02=taql,stopnot02=stopnot)
labels={
'manticore02':['manticore','Parallel ML tuple bindings, arithmetic and output / QuickJS'],
'plexil02':['PLEXIL','Sequential command nodes, locals, arithmetic and string expressions / QuickJS'],
'itoe02':['!itoe','Variable assignment, numeric expressions and output / QuickJS'],
'galveston02':['Galveston','Assembler labels, symbol stream, default jumps and termination / QuickJS'],
'taql02':['Table Query Language','Casacore CALC scalar expressions and string operations / QuickJS'],
'stopnot02':['Stopnotstop','Reversed line printing and arithmetic / QuickJS']}
refs={'manticore02':'https://github.com/ManticoreProject/manticore/tree/74b07c02ebc6c69764c1256ff0c02a921dcaefbb/src/regression-tests/goals',
'plexil02':'https://github.com/plexil-group/plexil/tree/0e7439fbcf9061b90e35a00e82ebdfa8257609f2/compilers/plexil/test/input',
'itoe02':'https://esolangs.org/w/index.php?title=!itoe&oldid=168834',
'galveston02':'https://esolangs.org/w/index.php?title=Galveston&oldid=131899',
'taql02':'https://casacore.github.io/casacore-notes/199.html',
'stopnot02':'https://esolangs.org/w/index.php?title=Stopnotstop&oldid=78458'}
def register(reg):
 tests={
 'manticore02':[('val _ = Print.printLn ("hi" ^ " world")','hi world\n'),('val _ = Print.printLn (Int.toString (let pval (a,b) = (6,7) in a*b end))','42\n')],
 'plexil02':[('Command print(...); Test: { Integer x = 7; print(x * 3); }','21'),('Command print(...); Join: { String a = "A"; print(a + "B"); }','AB')],
 'itoe02':[('ti x 7\nti y x*6\nado y','42\n'),('ado (9+6)/3','5\n')],
 'galveston02':[('A{NUL}{JMP}{END}bad[END]B{NUL}{NUL}','AB'),('a{JMP}{T}skip[T]2{LF}{NUL}{NUL}','a2\n')],
 'taql02':[('CALC 5+7*3','26\n'),('CALC SUBSTR(SREVERSE("abcde"),1,2)','dc\n'),(taql(stopnot('x"yz\n')),stopnot('x"yz\n'))],
 'stopnot02':[('POTS\nTNIRP ENIL DLROW OLLEH\nTRATS','HELLO WORLD\n'),('POTS\nYLTINIFNI TNIRP ENIL (9+5)*3\nTRATS','42\n')]}
 for k,t in tests.items():
  t.append((wrap[k]('Lake 5\n'),'Lake 5\n'))
  reg(k,'qjs',['--std','--script','/tools/ivy50602a/guest.js',k],t,refs[k])
