import re
def emit(s):
 assert '}' not in s and not re.fullmatch(r'\[[a-z]\]',s)
 return 'A()={'+s+'}'
wrap={'evinocu':emit}
labels={'evinocu':['Evinocu','Independent integer and recursive function interpreter / QuickJS']}
def register(reg):
 reg('evinocu','qjs',['--std','--script','/tools/comet06b.js'],[
 ('A()={Hello, World!}','Hello, World!'),
 ('[a]=4\nA([a])=<[a]=0 {done}\n{[a]}[a]=[a]-1:A([a])>','4321done'),
 ('[a]=15\nA([a])=<[a]/3=[b] {Y}{[b]}\n{N}>','Y5'),
 ('[a]=7\n[b]=[a]+35\nA()={[b]}','42'),
 ('[a]=1\nA([a])=<[a]=0 {zero}\n[a]=1 {one}>','one')
 ],'esolangs.org/wiki/Evinocu')
bad=[b'A()={unfinished',b'A()={[b]}',b'A()=[b]=[c]+1']
