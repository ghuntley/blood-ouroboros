import json
def encode(s):
    return json.dumps(s,ensure_ascii=False)+'\nout a\nend\n'
controls=[
    ('5: a - 1\njiz a e\nout a\njmp a\nend\n','54321'),
    ('out "a"; out "b"; end\njmp a\n','ab'),
    ('"test"\na + a\nout b\n','testtest'),
    ('jmp aa\n'+'end\n'*51+'out 42\n','42')]
negative='jmp unknown'
labels={'setlerv1':['Setler v1','Original Setler v1 subset / CPython WASI']}
wrap={'setlerv1':encode}
def register(reg):
    reg('setlerv1','python',['-B','/tools/spire48656d/setlerv1.py'],controls,'esolangs.org/w/index.php?title=Setler_v1&oldid=163232')
