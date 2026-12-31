def doif(s):
 return "PRINT {'"+s.replace('\\','\\\\').replace("'","\\'").replace('\n',r'\n').replace('\t',r'\t')+"'}\n"
wrap={'doif':doif}
labels={'doif':['Do-if','Independent Do-if interpreter / CPython WASI']}
negative='do PRINT {42}'
def register(reg):
 reg('doif','python',['-B','/tools/nova53a/run.py'],[('let $x = 0 do PRINT {$x} let $x = $x + 1 while $x < 4','0123'),("do PRINT {'yes'} if 2 = 2 do PRINT {'no'} if 3 < 1",'yes'),('let $x = 10 PRINT {$x * 4 + 2}','42'),(doif("A'B\\n\n"),"A'B\\n\n")],'esolangs.org/w/index.php?title=Do-if&oldid=149191')
