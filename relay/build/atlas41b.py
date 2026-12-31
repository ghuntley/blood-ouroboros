def encode(s):
    escapes={92:r'\\',34:r'\"',10:r'\n'}
    records=[];start=0
    for i,c in enumerate(s):
        if (ord(c)<32 and c!='\n') or ord(c)==127:
            if i>start:records.append('outputS "'+s[start:i].translate(escapes)+'"')
            records.append('outputC '+str(ord(c)))
            start=i+1
    if start<len(s) or not records:records.append('outputS "'+s[start:].translate(escapes)+'"')
    return '\n'.join(records)+'\n'
labels={'moremathrpn':['MoreMathRPN','Local finite rational stack and control flow subset / CPython WASI']}
wrap={'moremathrpn':encode}
controls=[
 ('0.[3]\n1/6\n+\noutputV','1/2'),
 ('5\nrepeat 3\n2\n*\nnext\noutputV','40'),
 ('chars "hi"\nhold len\ndel 0\nrepeat $len\noutputC ]0\ndel 0\nnext','hi'),
 ('1.5\n-2\n*\nden\noutputV','1'),
 ('repeat 4\n>>> 0\n>> 0\n*\noutputV\nnext','14916'),
 (encode('Hi "\\ \n'),'Hi "\\ \n')]
def register(reg):
    reg('moremathrpn','python',['-B','/tools/atlas41b/run.py'],controls,'esolangs.org/w/index.php?title=MoreMathRPN&oldid=191136')

def deva(s):
    from json import dumps
    assert s.endswith('\n')
    return 'दर्शय(' + '+'.join(dumps(piece,ensure_ascii=False) for piece in __import__('re').split(r'(?<=\\)(?=[nt])',s[:-1])) + ')\n'
