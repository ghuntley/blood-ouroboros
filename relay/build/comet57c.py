def emit(s):
    assert s.isascii() and '"' not in s and '\r' not in s and s.endswith('\n')
    return ''.join(':"'+line+'"' for line in s[:-1].split('\n'))+'|\n'
wrap={'synced':emit}
labels={'synced':['Synced','Synced synchronous operators / CPython WASI']}
negative='.1+9|'
def register(reg):
    reg('synced','python',['-B','/tools/comet57c.py'],[
       ('.2+1:$|\n.3*0:$|','5\n6\n'),
       ('.3^-1:$~|\n.1|','2\n1\n0\n'),
       ('.65;$|','A\n'),(':"Hello, World!"|','Hello, World!\n')],'esolangs.org/w/index.php?title=Synced&oldid=75456')

import orbit40a,teamrustp
from functools import lru_cache
class Operator(str):pass
def mapped(s):
    if not isinstance(s,orbit40a.Emitted):return emit(s)
    left,right=s.split('__INSERT_TABLE__')
    source=Operator((emit(left)[:-2] if left else '')+'__INSERT_TABLE__'+emit(right))
    source.plain=s.plain
    return source
def vine(s):
    if not isinstance(s,Operator):return orbit40a.vine(s)
    text=s.plain.translate({34:r'\"',92:r'\\',123:r'\{',10:r'\n',13:r'\r',9:r'\t',0:r'\0'})
    return ('pub fn main(&io: &IO) { for c in "'+text+
            r'" { io.print(":\"PSH {c as N32}\":\"PPC\""); } io.println(":\"HLT\"|"); }'+'\n')
@lru_cache(maxsize=128)
def encode_char(c):
    return emit(orbit40a.expand(c))[:-2]
wrap={'synced':mapped,'orbitvine':vine}
teamrustp.encoders['synced']=encode_char
