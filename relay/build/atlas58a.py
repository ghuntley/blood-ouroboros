import re
def pilot(s):
    assert s.endswith('\n') and '\r' not in s and not re.search(r'[$#][A-Za-z]',s)
    return ''.join('T:'+part+'\n' for part in s[:-1].split('\n'))
wrap={'pilot':pilot}
labels={'pilot':['PILOT','PILOT line commands and label machine / Python WASI']}
controls=[('C:#X=6*7\nT:#X\n','42\n'),('C:#N=0\n*TOP C:#N=#N+1\nT:#N\nJ(#N<3):*TOP\nE:\n','1\n2\n3\n'),('U:*P\nT:end\nE:\n*P T:hello\nE:\n','hello\nend\n'),(pilot('ab\ncd\n'),'ab\ncd\n')]
def register(reg):
    reg('pilot','python',['-B','/tools/atlas58a/pilot.py'],controls,'en.wikipedia.org/w/index.php?title=PILOT&oldid=1346426563')
