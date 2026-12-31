import json
D='__INSERT_TABLE__'
class Frame(str):pass
def pub(s):
 assert s.isascii() and s.endswith('\n')
 return '.NOFILL\n.TURN ON "{"\n'+''.join('{"'+row.replace('"','""')+'"}\n' for row in s[:-1].split('\n'))
def timber(s):
 return 'module Relay where\nimport POSIX\nroot :: World -> Cmd () ()\nroot w = do\n  env = new posix w\n  env.stdout.write '+json.dumps(s)+'\n  env.exit 0\n'
def table(s,k):
 if k=='nah02':return chunk(s,True)
 if k=='sigq02':return s.translate({i:'{'+str(i)+'}.\n' for i in range(128)})
 if k=='mention02':return s.translate({i:'v 0 '+format(i,'08b')+';o 1\n' for i in range(128)})
 raise ValueError(k)
def num(s,k):
 assert s.isascii()
 y=Frame(D.join(table(t,k) for t in s.split(D)))
 y.original=s
 return y
def sigq(s):return num(s,'sigq02')
def mention(s):return num(s,'mention02')
def chunk(s,join):
 n=len(s);assert n
 tail=f'make 0x{n-1} fuck {n-1}x{n-1}\n' if n>1 else ''
 if join:tail+=f'make {2*n-1} fuck 0\n'
 data=(s[1:]+s[:1]).translate({i:str(i)+',' for i in range(128)})[:-1]
 return data+f' my ass\n0-{n-1} needs more character development\n'+tail
def nah(s):
 assert s.endswith('\n') and s.isascii()
 parts=s[:-1].split(D)
 y=Frame(D.join(chunk(t,i>0) if t else '' for i,t in enumerate(parts))+'0 go touch grass\n')
 y.original=s[:-1];return y
def pocket(t):
 from goteamcd import single
 return "row=''; sep=''; for c in "+single(t.original+'\n').replace('$',r'\x24')+" do row+=sep+'{'+str(ord(c))+'}.'; sep='\\n'; if row.length>=512 then print(row); row=''; sep='' end end if row.length>0 then print(row) end \n"
def lily(t):
 a=','.join(json.dumps(table(chr(i),'mention02')[:-1]) for i in range(128))
 return 'var text = '+json.dumps(t.original)+'\nvar codes = ['+a+']\nvar b=text.to_bytestring()\nvar rows: List[String] = []\nfor i in 0...b.size()-1: {\n rows.push(codes[b[i].to_i()])\n if rows.size()==1024: {\n  print(rows.join("\\n"))\n  rows.clear()\n }\n}\nif rows.size()>0: {print(rows.join("\\n"))}\n'
def kuroko(t):
 def quote(s):
  return "'"+json.dumps(s)[1:-1].replace('\\"',r'\x22').replace("'",r'\x27').replace('#',r'\x23')+"'"
 return """def batch(s,join):
    let n=len(s)
    for c in s[1:]:
        print(str(ord(c))+',',end='')
    print(str(ord(s[0]))+' my ass')
    print(f'0-{n-1} needs more character development')
    if n>1:
        print(f'make 0x{n-1} fuck {n-1}x{n-1}')
    if join:
        print(f'make {2*n-1} fuck 0')
"""+''.join('batch('+quote(x)+','+str(i>0)+')\n' for i,x in enumerate(t.original.replace(D,'\0'+D+'\0').split('\0')) if x)+"print('0 go touch grass')\n"
wrap=dict(sigq02=sigq,mention02=mention,nah02=nah,timber02=timber,pub02=pub)
hosts=dict(pocket=pocket,lily=lily,kuroko=kuroko)
labels={'sigq02':['Sigq','Boolean and integer variables, predicates, logic and output / QuickJS'],
'mention02':['Mention','Binary variables, mention history, subtraction and branches / QuickJS'],
'nah02':['Nah bro','Stack arithmetic, vector ranges, character conversion and concatenation / QuickJS'],
'timber02':['Timber','POSIX root commands, strings, numeric expressions and forall / QuickJS'],
'pub02':['PUB','Stanford PUB computed text in NOFILL mode / QuickJS']}
refs={'sigq02':'https://esolangs.org/w/index.php?title=Sigq&oldid=166117',
'mention02':'https://esolangs.org/w/index.php?title=Mention&oldid=187262',
'nah02':'https://esolangs.org/w/index.php?title=Nah_bro&oldid=193369',
'timber02':'https://publications.lib.chalmers.se/records/fulltext/124065.pdf#page=48',
'pub02':'https://www.saildart.org/PUB.TES%5BS%2CDOC%5D'}
def register(reg):
 tests={
 'sigq02':[('0 #= !?!  0.','\x05'), ('0 ^= ! 0? [ {65}. ] 0! 0.','A0'),('0 #= !?! *0 0.','1')],
 'mention02':[('v 0 1;v 1 101;v 10 -;o 0','4'),('v 0 0;B 11;v 0 1;v 1 1000001;o 1','A')],
 'nah02':[('7,6 my ass\nmake 1 get 0 pregnant\n0 go touch grass','42\n'),('65,66 my ass\n0-1 needs more character development\nmake 1 fuck 0\n0 go touch grass','AB\n')],
 'timber02':[(timber('').replace('env.stdout.write ""','env.stdout.write (show (7*6))'),'42'),(timber('').replace('env.stdout.write ""','forall i <- [1..3] do\n    env.stdout.write (show i ++ " ")'),'1 2 3 ')],
 'pub02':[('.NOFILL\n.TURN ON "{"\nA = {(6*7)}.','A = 42.\n'),('.NOFILL\n.TURN ON "{"\n{("one" & "two")} {(LENGTH "text")}','onetwo 4\n')]}
 for k,t in tests.items():
  t.append((wrap[k]('Cove "8"\n'),'Cove "8"\n'))
  reg(k,'qjs',['--std','--script','/tools/arc53802a/guest.js',k],t,refs[k].removeprefix('https://'))
