
D='__INSERT_TABLE__'
def table(d):return d.translate({i:'WRITE -4 '+str(i)+'\n' for i in range(128)})
class Program(str):pass
def encode(s):
 assert s.isascii()
 t=Program(D.join(table(part) for part in s.split(D)));t.source=s
 return t
controls=[('WRITE 1 6\nWRITE 2 7\n1 * 2\nWRITE -1\n','42'),('65\nWRITE 3\nREAD 3\nWRITE -4\n','A'),('WRITE 1 5\n13\nWRITE -1 # ^ 1\n','8'),(encode('YES!'),'YES!')]
bad=['WRITE -2 1','WRITE 1 3\n2 ? 3']

wrap={'readwrite32':encode}
labels={'readwrite32':['ReadWrite','Memory addresses and register arithmetic / CPython WASI']}
def register(reg):
 reg('readwrite32','python',['-B','/tools/ivy50632c/main.py'],controls,'esolangs.org/w/index.php?title=ReadWrite&oldid=86753')
