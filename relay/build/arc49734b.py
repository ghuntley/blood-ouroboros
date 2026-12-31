D='__INSERT_TABLE__'
class Code(str):pass
def table(s):return ''.join(' '.join(map(str,map(ord,s[i:i+65536])))+(' ' if i+65536<len(s) else '') for i in range(0,len(s),65536))
def encode(s):
 assert s and s.isascii()
 x=Code('INSERT TO CONSOLE AS ASCII: '+(' '+D+' ').join(map(table,s.split(D)))+' \n\n')
 x.payload=s
 return x
wrap={'waid34':encode}
labels={'waid34':['Waïdyoudoudat','Numbered integers, counted bodies, conditional repetition and ASCII output / CPython WASI']}
controls=[(encode('abc?\n'),'abc?\n'),('CREATE VARIABLE TYPE INT: 7 3\n\nREPEAT WHILE: VAR!7 SUPERIOR 0 2\n\nINSERT TO CONSOLE: VAR!7\n\nDECREASE VARIABLE: 7\n\nEND OF REPEAT WHILE:\n\n','321'),('CREATE VARIABLE TYPE INT: 0 41\n\nINCREASE VARIABLE: 0\n\nINSERT TO CONSOLE: VAR!0\n\n','42')]
negative='INSERT TO CONSOLE: 4\n'
def register(reg):reg('waid34','python',['-B','/tools/arc49734b/run.py'],controls,'esolangs.org/w/index.php?title=Wa%C3%AFdyoudoudat&oldid=180627')
