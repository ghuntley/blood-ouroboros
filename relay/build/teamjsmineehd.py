def say(s):
 assert s.endswith('\n')
 t=s[:-1]
 q="'" if t.count("'")<=t.count('"') else '"'
 alt='"' if q=="'" else "'"
 return 'log('+q+t.replace(q,q+'+'+alt+q+alt+'+'+q)+q+');\n'
wrap={'escript':say}
labels={'escript':['escript (Chien Tran)','chientrm/es / QuickJS']}
tests=[('log(6 * 7);','42\n'),('inc = a => (a + 1) log(inc(9))','10\n')]
def register(reg):
 reg('escript','qjs',['--std','--script','/tools/teamjsmineehd-escript.js'],tests,'github.com/chientrm/es/tree/8c26eb68c34576a24eeb266244ba5c79303485ef')
