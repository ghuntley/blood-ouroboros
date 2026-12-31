def emit(s):
    assert '?' not in s and '\n' not in s
    return ';;"'.join('"'+p+'"?;;?' if p else '' for p in s.split('"'))
wrap={'happy':emit}
labels={'happy':['Happy','Happy register and conditional subset / CPython WASI']}
controls=[('"Hello, World!"a;;a','Hello, World!'),('"4"a"3"b*a?b;;b','7'),('"0"a<2<a;;X;;Y','Y'),(emit('a"b'),'a"b')]
def register(reg):
    reg('happy','python',['-B','/tools/pulse44d/main.py'],controls,'esolangs.org/wiki/Happy')
