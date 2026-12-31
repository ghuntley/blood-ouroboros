
D='__INSERT_TABLE__'
def table(d):
 return d.translate({i:'w1ss' if i==32 else 'w1sl' if i==10 else 'w1c'+chr(i) for i in set(map(ord,d))})
class Program(str):pass
def encode(s):
 t=Program(D.join(table(part) for part in s.split(D)));t.source=s
 return t
controls=[('w1*n6n7','42'),('vknskn12c=vkn12w3cscacy','say'),('w3n12ssc!','12 !'),('w1+n12z2','10')]
bad=['skn12','w2c!']

wrap={'linecode32':encode}
labels={'linecode32':['Linecode','Typed variables, conditional execution and prefix expressions / CPython WASI']}
def register(reg):
 reg('linecode32','python',['-B','/tools/ivy50632e/main.py'],controls,'esolangs.org/w/index.php?title=Linecode&oldid=129297')
