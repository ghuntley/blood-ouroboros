D='__INSERT_TABLE__'
def enc(c):return '@'+str(ord(c))+'$'
def table(s):return s.translate({i:enc(chr(i)) for i in range(128)})
def emit(s):
    assert s.isascii()
    z=Link(D.join(map(table,s.split(D)))+'\n')
    z.raw=s
    return z
def parent(s):
    from teamjsiljm import lit
    return "pass = (x, cb) -> cb x\nawait pass "+lit(s.raw+'\n')+", defer out\nconsole.log out.replace /[^]/g, (c) -> '@'+c.charCodeAt(0)+'$'\n"
import json
class Link(str):pass
def eighth(s):
    return json.dumps(s)+' . bye\n'
cases=[('@65$+$+$','ABC'),('@3L0{!-}','321'),('#1@8#2@^%1+$','A'),(emit('Hi\n'),'Hi\n')]
bad=[b'@-',b'%']

wrap={'atnum00':emit}
labels={'atnum00':['@NUM','Unsigned @NUM addressed cell interpreter / C WASI']}
def register(reg):
    reg('atnum00','ivy50600e',[],cases,'esolangs.org/wiki/@NUM')
