def debruijn(s):
 assert '"' not in s and '\\' not in s.replace('\\x','')
 return '"'+s+'"\n'
wrap={'debruijn':debruijn}
labels={'debruijn':['DeBruijn','Andrew-LLL1210/debruijn-interpreter']}
def register(reg):
 reg('debruijn','python',['-B','/tools/pyad36/run.py'],[('"hello\\n"','hello\n'), ('"a" 1','a'), ('0 "a" "b"','ab')],'github.com/Andrew-LLL1210/debruijn-interpreter')
def anitcode(s):
 assert s.endswith('\n')
 text=s[:-1].replace('\\',r'\x5c').replace('\n',r'\x0a').replace('\r',r'\x0d').replace('"',r'\x22').replace("'",r'\x27')
 return "let msg = '"+text+"'\nprint(msg)\n"
