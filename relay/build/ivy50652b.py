def w4ng52(s):
 assert len(s)>8 and ' | ' not in s and s[1]!=s[2:4]
 return '[ { '+' | '.join([s[:1],s[1],s[2:4],s[4:]])+' } ]\n'
wrap={'w4ng52':w4ng52}
labels={'w4ng52':['W4ng =','Deterministic finite Wang tilings with edge serialization / CPython WASI']}
controls=[('[ { a | b | c | d } ]\n','abcd'),('[ { a | b | c | d } | { w | y | z | a } ]','abcdwyza'),('[ { a | b | c | d } | { x | c | f | g } ]','abcd\nxcfg'),('[ { a | b | c | d } | { x | y | z | q } ]','abcd')]
negative='[ { x | y } ]\n'
def register(reg):reg('w4ng52','python',['-B','/tools/ivy50652b/run.py'],controls,'esolangs.org/wiki/W4ng_%3D')
