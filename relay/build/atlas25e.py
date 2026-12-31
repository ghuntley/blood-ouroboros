def emit(s):
    assert '"' not in s and '\r' not in s
    return '#'+r'\o'.join('"'+line+'"o' for line in s.split('\n'))+'$\n'
wrap={'collab':emit}
labels={'collab':['Collab','Local Collab deque and tape interpreter / CPython WASI']}
def register(reg):
    reg('collab','python',['-B','/tools/atlas25e/run.py'],[
        ('#:+++++:+++ko<o*o$','353'),
        ('#"back""front"<o*o$','backfront'),
        ('#:+++:++++ak o$','4'),
        ('#:++++k*.o<o$','4'),
        ('#"ok":?.o\\o$','ok\n'),
        (emit('Big\n\\slash\nX'),'Big\n\\slash\nX')],'esolangs.org/wiki/Collab')

def single(s):
    assert s.isascii()
    body=s.translate({92:r'\\',39:r"\'",34:r'\x22',10:r'\n',13:r'\r',9:r'\t'})
    return "FuncCall(Function=Print(Contents=String('"+body+"'),End=String('')))\n"
wrap['astlang']=single
