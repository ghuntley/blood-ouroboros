import json
D='__INSERT_TABLE__'
class Program(str):pass
def expand(s):return s.translate({i:'x+%d#'%i for i in range(128)})
def mine(s):
    assert s.isascii()
    p=Program(D.join(map(expand,s.split(D))))
    p.payload=s
    return p
def key(s):
    if isinstance(s,Program):
        return 's='+json.dumps(s.payload)+';for(i=1;i<=sizeof(s);i++)printf("x+%d#",ascii(substr(s,i,1)))\n'
    return 'printf("%s",'+json.dumps(s)+')\n'
wrap={'keykit':key,'minez':mine}
labels={'keykit':['KeyKit','KeyKit integer and ASCII string loops / QuickJS WASI'],'minez':['Minez','Minez signed registers, pointer, additive stack, loops / QuickJS WASI']}
bad={'keykit':'printf("%s",substr("ab",1,1)','minez':'_'}
def register(reg):
    reg('keykit','qjs',['--std','--script','/tools/arc49720a.js'],[
        ('printf("%s",ascii(65))','A'),('x=2;for(i=1;i<=4;i++)printf("%d ",x+i)','3 4 5 6 '),('printf("%d",ascii(substr("abc",2,1)))','98'),('printf("%s",substr("abcdef",3,3))','cde')
    ],'github.com/nosuchtim/keykit/blob/f5cf203cc3857766534ab614ce65b2e6c58f1e69/doc/language.html')
    reg('minez','qjs',['--std','--script','/tools/arc49720b.js'],[
        ('+60@>+5_#','A'),('+4[>+17<-]>#','D'),('+98#x+67#','bC'),('>8+66>0+9>8-#;','A')
    ],'esolangs.org/w/index.php?title=Minez&oldid=208144')
