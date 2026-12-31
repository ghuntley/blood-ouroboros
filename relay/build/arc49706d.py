import json
end='I AM DONE WITH THIS SHIT'
branch='HOW ABOUT I FUCK YOUR ASS? '
def block(s):return 'I WILL SHOW YOU WHAT I AM REALLY CAPABLE OF\n'+s+'\n'+end+'\n'
def emit(s):
 assert s.endswith('\n')
 return block('message = '+json.dumps(s[:-1])+'\nSAY message')
wrap={'aggaplo':emit}
labels={'aggaplo':['AggressionAplo','Imperative block interpreter with comparisons and assignment / QuickJS']}
def register(reg):
 reg('aggaplo','qjs',['--std','--script','/tools/arc49706d.js'],[
 (block('keys = 25\nprice = 15\n'+branch+'keys >= price AND ALSO keys > 0\nkeys = keys - price\nSAY keys\n'+end),'10\n'),
 (block(branch+'2 > 3\nSAY 1\nSHOW ME THE OTHER WAY\nSAY 0\n'+end),'0\n'),
 (block('greeting = "Hello"\nSAY greeting'),'Hello\n')
 ],'esolangs.org/wiki/AggressionAplo')
bad=[s.encode() for s in ['SAY 42',block('SAY z'),block(branch+'1 > 2')]]
