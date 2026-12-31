import json
start='please import io thank you\n'
def pr(x):return 'please ioのprint('+x+') thank you\n'
def emit(s):return start+pr(json.dumps(s))
wrap={'atamaga':emit}
labels={'atamaga':['Atamagaokashii','Typed Program assignments and io module subset / QuickJS']}
def register(reg):
 reg('atamaga','qjs',['--std','--script','/tools/arc49706c.js'],[
 (start+'Programさん、please reserve x: int thank you\nProgramさんはxに3をあげる\n'+pr('x * 16 - 1'),'47'),
 (start+pr('2 + 3 * 4'),'14'),(start+pr('"Hello, world!"'),'Hello, world!'),
 (start+'Programさん, please reserve a: string thank you\nProgramさんはaに"ok"をあげる\n'+pr('a')+pr('a'),'okok')
 ],'esolangs.org/wiki/Atamagaokashii')
bad=[x.encode() for x in [pr('42'),start+pr('z'),start+'Programさんはyに2をあげる']]
