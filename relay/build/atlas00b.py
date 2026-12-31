def encode(s):
    assert s.endswith('\n')
    return '"'+s[:-1].replace('\\','\\\\').replace('"','\\"')+'"'+chr(10)
wrap={'basis':encode}
labels={'basis':['Basis','single-stack expression subset / CPython WASI']}
controls=[('69 108:7-:8+:8-:9+:6+,','t\n'),('19 7$-','-12\n'),('6:*.1+','3637\n'),('65,.66,','AB\n'),('"ab":+\\!+','abab!\n')]
def register(reg):
    reg('basis','python',['-B','/tools/atlas00b/basis.py'],controls,'esolangs.org/w/index.php?title=Basis&oldid=97021')
