from json import dumps
def lpc(s):
 if s.endswith('\n') and '\nLPCEND\n' not in '\n'+s:
  return 'void create(){write(@LPCEND\n'+s+'LPCEND\n);}\n'
 return 'void create(){write('+dumps(s,ensure_ascii=False)+');}\n'
wrap={'lpc':lpc}
labels={'lpc':['LPC','LPC create method and scalar efuns on QuickJS']}
def register(reg):
 reg('lpc','qjs',['--std','--script','/tools/nova48b.js'],[
 ('void create(){int n=6;n=n*7;write(n);}','42'),
 ('void create(){string x="aBc";write(capitalize(lower_case(x))+"!");write(strlen(x));}','Abc!3'),
 ('void create(){write(17/5+2*3);}','9')],'www.ldmud.eu/lpc-intro.html')
negative='void create(){int n="bad";write(n);}'
