import ivy50648b,spr52015f as ex,spr52015e as lj,spr52015b
prefix='* * |=:|> seed\nseed * =:|> '
def lig(s):
 assert s.endswith('\n') and s[:-1].replace(ex.D,'').isalnum()
 return prefix+s
def driver(s):
 # Smellcode's emit has a final LF. Move fixed LJAPL instructions for
 # the new rules into the Exechars prelude before existing page calls.
 pre=ivy50648b.emit(prefix)[:-1]
 assert s.payload.startswith(pre)
 r=ex.exechars(lj.lj(s.payload[len(pre):]))
 keys='0123456789acn*+|'
 body=''.join('o'+format(keys.index(c),'x') for c in lj.body(pre))
 v=spr52015b.Generated(r.prefix+body+r[len(r.prefix):])
 v.prefix=r.prefix+body;v.tail=r.tail;v.payload=r.payload
 return v
wrap={'ligsun47':lig}
labels={'ligsun47':['Ligature Machine','Ordered pair rewriting on empty input / CPython WASI']}
negative='* * =: deleted'
def register(reg):
 reg('ligsun47','python',['-B','/tools/sun56047e/lig.py'],[('* * |=:|>> A','A\n'),('* * |=:|> A\nA * |=:|>> B','AB\n'),('* * |=:|> A\nA * =:| X\nX * =:|> B','B\n')],'esolangs.org/w/index.php?oldid=169924')
