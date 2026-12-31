import atlas27a
def selfcode(s):
    return atlas27a.encode(s).rstrip('\n').replace('"',r'\x22')
def encode(s):
    assert not set(s).intersection('"\r\n')
    return '+1\n+2\n"'+s+'":1\n1:2\n2 ->\n$\n'
wrap={'stactal':encode,'selflang':selfcode}
labels={'stactal':['Stactal','Independent Stactal interpreter / CPython WASI']}
controls=[
 ('+1\n+2\n"A":1\n"B":1\n1 > 2\n1:2\n2 ->\n2 ->\n$', 'ABAB'),
 ('+1\n#2#:1\n#2#:1\n1?\n{4}\n"BAD":1\n[4]\n1 ->\n$', '22'),
 ('+1\n"A":1\n"B":1\n1?\n$\n1 ->\n$', 'BA'),
 (encode('Hello World!'),'Hello World!')]
def register(reg):
 reg('stactal','python',['-B','/tools/atlas27e.py'],controls,'esolangs.org/wiki/Stactal')
