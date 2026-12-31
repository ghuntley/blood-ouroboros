import json
def encode(s):
 assert s.endswith('\n')
 return 'pootis { '+json.dumps(s[:-1])+' }\n'
wrap={'pootis':encode}
labels={'pootis':['Pootis','Procedures, numbered variables and jumps / CPython WASI']}
negative='poot -1'
tests=[('poot 1\ndispense "4" in 1\nheal "3" to 1\nshoot "2" to 1\npootis { "score ", 1 }','score 5\n'),('erectin a medigun\npootis { "Healed ", 1\' }\nbuilt medigun\nuse medigun { "Sam" }','Healed Sam\n'),('poot 1\njump if 1 is "0"\nnote No\nnote Yes','Yes\n'),(encode('a"b\\c\n'),'a"b\\c\n')]
def register(reg):
 reg('pootis','python',['-B','/tools/pulse50c/pootis.py'],tests,'esolangs.org/w/index.php?title=Pootis&oldid=163573')
