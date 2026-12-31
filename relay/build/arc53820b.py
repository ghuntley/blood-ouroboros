import ivy50606b as cont
D=cont.D
def bits(n):return ''.join('to' if n>>i&1 else 'o' for i in range(8))
lut={i:bits(i) for i in range(128)}
class Code(str):pass
def emit(s):
 assert s.isascii()
 z=Code(D.join(x.translate(lut) for x in s.split(D)))
 z.plain=s
 return z
def expand(d,k):
 return d.translate(lut)
wrap={'orplus320':emit}
labels={'orplus320':['Or+3','Boolean stack and little-endian bit I/O / CPython WASI']}
bad={'orplus320':'tox'}
def register(reg):
 reg('orplus320','python',['-B','/tools/arc53820b.py'],[('nooooootoo','A'),('tfrooooootoo','A'),('tcfotooooooo','\x03'),('sfooooooooh','\0')],'esolangs.org/w/index.php?title=Or%2B3&oldid=173992')
