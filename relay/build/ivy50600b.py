D='__INSERT_TABLE__'
def table(x):return ''.join('INS '+c+'\n' for c in x)
class Code(str):pass
def emit(s):
    def encode(x):return ''.join(('INS '+c+'\n') if ' '<=c<='~' and c!='"' else 'ASC %02X\nreg\n'%ord(c) for c in x)
    v=Code('key delete\n'+D.join(map(encode,s.split(D)))+'key ctrl-p\n')
    v.text=s
    return v
cases=[('key delete\nINS A\nINS B\nKEY BS\nkey ctrl-p','A'),('key delete\nASC 43\nreg\nKEY CTRL-A\nKEY CTRL-C\nKEY CTRL-BS\nKEY CTRL-V\nkey ctrl-p','CC'),('ASC 00\nCMP\nJ 6\nKEY DELETE\nINS Z\nkey ctrl-p','Z'),(emit('hi!\n'),'hi!\n')]
bad=[b'ASC GG',b'KEY BAD']

wrap={'beditasm':emit}
labels={'beditasm':['Beditasm','Beditasm virtual binary editor and register machine / CPython WASI']}
def register(reg):
    reg('beditasm','python',['-B','/tools/ivy50600b/main.py'],cases,'esolangs.org/wiki/Beditasm')
