import nova25a
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def ident(c):return c if c.isalnum() else 'q'+str(ord(c))
def table(d):return d.translate({ord(c):'p'+ident(c)+' a posterdati ' for c in set(d)})
class Source(str):pass
def mono(s):
 assert s.isascii()
 h="Lei ha clacsonato "+''.join("voglio p"+ident(c)+", Mascetti come se fosse "+str(ord(c))+" " for c in sorted(set(s.replace(D,'')+alpha)))
 t=Source(h+D.join(table(x) for x in s.split(D))+"vaffanzum!")
 t.raw=s;t.header=h
 return t
def loop(labels,sep):
 return f'''set tokens (split "{labels}" "{sep}")
for (decl int i) (< i (size tokens)) (inc i)
 out "p" tokens<i> " a posterdati " console
end for
'''
def ursa(s):
 return 'decl string<> tokens\nout "'+s.header+'" console\n'+loop(D,'').join(loop(','.join(map(ident,x)),',') if x else '' for x in s.raw.split(D))+'out "vaffanzum!" console\n'
prior={'ursa':ursa}
wrap={'mono18':mono}
labels={'mono18':['Monicelli','Arithmetic, typed variables and console output / C17 WASI']}
controls={'mono18':[('Lei ha clacsonato 5 più 3 per 2 a posterdati vaffanzum!','11\n'),('Lei ha clacsonato voglio x, Mascetti come se fosse 65 x a posterdati x come fosse x più 1 x a posterdati vaffanzum!','AB'),('Lei ha clacsonato voglio pippo, Necchi pippo come fosse 33 diviso 4 meno 12 pippo a posterdati vaffanzum!','-4\n')],
'ursa':nova25a.tests['ursa']+[('decl string<> tokens\n'+loop('hello,world',','),'phello a posterdati pworld a posterdati ')]}
bad={'mono18':'Lei ha clacsonato missing a posterdati','ursa':'decl int i\nset i "hi"'}
def register(reg):
 reg('mono18','sky58018c',[],controls['mono18'],'github.com/esseks/monicelli/tree/07d389c3bb5cd670f1aa3d543c9a29fa4369243e')
 reg('ursa','python',['-B','/tools/sky58018c/ursa.py'],controls['ursa'],'rosettacode.org/wiki/Category:Ursa')
