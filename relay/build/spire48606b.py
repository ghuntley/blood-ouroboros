def emit(s):
 assert '"' not in s and len(s)>1
 return '"'+s+'"\n'
wrap={'phurb':emit}
labels={'phurb':['Phurb','Independent assignment, expression and skip evaluator / QuickJS']}
def register(reg):
 reg('phurb','qjs',['--std','--script','/tools/spire48606b.js'],[
 ('a=7 b=6 c={a*b} "c"','42'),
 ('a=12 b=9 c={a$b} "first:""c"','first:129'),
 ('a=2 #a"bad""bad""ok"','ok'),
 ('r=55 x=5 z={r/x} "z"','11')
 ],'esolangs.org/wiki/Phurb')
bad=[b'a={z+2}',b'"bad',b'#4!']
