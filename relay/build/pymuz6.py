from goteaml import line
def pyaether(s):
 t=line(s)
 assert not t.endswith((' ','\t')) and '\n' not in t and '\r' not in t
 return 'echo text '+t+'\n'
wrap={'pyaether':pyaether}
labels={'pyaether':['Aether (SpideyBash4116)','SpideyBash4116/Aether']}
def register(reg):
 reg('pyaether','python',['-B','/tools/pymuz6/ae.py'],[('x := 6\nx = x * 7\necho var x\n','Initialized x\nUpdated x\n42\n'),('2 ** 3 + 4','12\n'),(pyaether('abc\n'),'abc\n')],'github.com/SpideyBash4116/Aether')
