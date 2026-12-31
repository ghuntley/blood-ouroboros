def encode(s):
    assert s.isascii() and s.endswith('\n') and '\r' not in s
    return 'VAR:NL\nCNT:10\nLOD:NL\n'+''.join('TXT:'+l+'\nASI:NL\n' for l in s[:-1].split('\n'))+'END:\n'
wrap={'duzitdo19':encode}
labels={'duzitdo19':['Duzitdo?','Stored value machine with comparison state and calls / CPython WASI']}
controls=[
 ('VAR:x\nCNT:6\nLOD:x\nCNT:7\nMUL:x\nLOD:x\nOUT:x','42'),
 ('VAR:x\nCNT:65\nLOD:x\nCNT:5\nGRT:x\nYJP:ok\nTXT:error\nTAG:ok\nASI:x','A'),
 ('DEF:write\nTXT:abc\nDEF:write\nSYS:\nYCL:write\nCAL:write','abcabc'),
 (encode('Hi\none\n'),'Hi\none\n')]
reject='BAD:abc\n'
def register(reg):reg('duzitdo19','python',['-B','/tools/spire48619a/duz.py'],controls,'esolangs.org/wiki/Duzitdo%3F')
