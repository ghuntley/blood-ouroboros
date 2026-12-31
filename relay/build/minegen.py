def _print_literal(s):
 assert s.endswith('\n')
 return "print '"+s[:-1].replace('\\','\\\\').replace("'","\\x27").replace(",","\\x2c").replace('\n','\\n').replace('\r','\\r').replace('"','\\x22')+"'\n"
def genesiscarlos(s):
 assert s.endswith('\n')
 run='\\'*2048
 if run not in s:return _print_literal(s)
 fields=[]
 for i,part in enumerate(s[:-1].split(run)):
  if i:fields.append('b')
  if part:fields.append(_print_literal(part+'\n')[6:-1])
 return "str b equals '"+run+"'\nprint "+','.join(fields)+'\n'
wrap={'genesiscarlos':genesiscarlos}
labels={'genesiscarlos':['Genesis (Lopez)','CarlosL03/Genesis-Language-Interpreter']}
def register(reg):
 reg('genesiscarlos','python',['-B','/tools/minegen/run.py'],[("int x equals 39\nadd 3 to x\nprint x\n","42\n"),("str n equals 'Ada'\nprint 'Hi ',n\n","Hi Ada\n"),(genesiscarlos("π ' ,\n\\z\n"),"π ' ,\n\\z\n")],'github.com/CarlosL03/Genesis-Language-Interpreter/tree/47087aee278f84e7c862dde550243673cbfaec4f')
