import re
def susa(s):
 assert s.endswith('\n')
 result=[]
 for line in s[:-1].split('\n'):
  assert (len(line)-len(line.rstrip(chr(92))))%2==0
  text=re.sub(r"\\.|'",lambda m: "' + \"'\" + '" if m[0]=="'" else m[0],line)
  result.append("PRINT '"+text+"'\n")
 return 'START\n'+''.join(result)+'END\n'
wrap={'susa':susa}
labels={'susa':['SUSA','SUSA Studio IDE / QuickJS']}
tests=[('START\nUSE x = 6\nPRINT x * 7\nEND\n','42\n'),('START\nPRINT "red" + "fox"\nEND\n','redfox\n')]
def register(reg):
 reg('susa','qjs',['--std','--script','/tools/teamjsmineqto-susa.js'],tests,'github.com/saketh-nandu/susa1/tree/1a538944fd9f1fd1c7dd0303faa660ec8c43640e')
