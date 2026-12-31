"""VAR wrapper for Marcus Hansson's 2018 implementation."""
import re
def encode(s):
    out=['VAR lf 9','INC lf']
    for item in re.findall(r'[\x20-\x21\x23-\x2e\x30-\x7e]{1,8192}|[\s\S]',s):
        if item=='\n':
            out.append('OUT lf[0] 0')
        elif len(item)==1:
            out.append('OUT %d 0'%ord(item))
        else:
            out.append('OUT "'+item+'" 0')
    return '\n'.join(out)+'\n'
wrap={'varmh':encode}
labels={'varmh':['VAR','VAR control-flow subset / CPython WASI']}
controls=[
('VAR c 62\nVAR n 3\nWHL n\nINC c 1\nOUT c[0] 0\nDEC n 1\nEND\nOUT 10 0\n','?@A\n'),
('VAR n "36"\nINT n\nINC n 6\nSTR n\nOUT n\n','42\n'),
('VAR z 0\nCON z\nOUT "no"\nEND\nINC z 1\nCON z\nOUT "yes"\nEND\n','yes\n'),
(encode('a"b//c\nX\\Y'),'a"b//c\nX\\Y')]
def register(reg):
    reg('varmh','python',['-B','/tools/ln38/varmh.py'],controls,'github.com/machalvan/VAR/tree/686cf7af65717b09564a2c75784bfe4c1160e138')
