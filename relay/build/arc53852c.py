D='__INSERT_TABLE__'
def encode(s):return s.translate({i:'TERM IS '+str(i)+'\n' for i in range(128)})
class Code(str):pass
def ais52(s):
 assert s.isascii()
 p=Code(D.join(encode(x) for x in s.split(D)));p.source=s;return p
wrap={'ais52':ais52}
labels={'ais52':['A IS B','Referenced integer variables, offsets, IF and LINE control / CPython WASI']}
controls=[('AA IS 65\nBB IS AA AND 2\nAA IS 66\nTERM IS BB','D'),('AA IS 66\nBB IS AA\nBB IS 67\nTERM IS AA','C'),('AA IS 65\nTERM IS AA\nAA IS AA AND 1\nIF AA IS NOT 68 THEN LINE IS 2','ABC'),('TERM IS H\nTERM IS i\nTERM IS 33','Hi!')]
negative='TERM IS ZZ'
def register(reg):reg('ais52','python',['-B','/tools/arc53852c/run.py'],controls,'esolangs.org/wiki/A_IS_B')
