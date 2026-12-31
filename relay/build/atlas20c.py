def meow(s):
    assert '\r' not in s
    commands=[]
    for i,line in enumerate(s.split('\n')):
        if i:
            commands.append('outc 10')
        for j,piece in enumerate(line.split('"')):
            if j:
                commands.append('outc 34')
            if piece:
                commands.append('prtstr '+piece)
    return '\n'.join(commands)+'\n'
def encode(s):
    assert s.endswith('\n') and '"' not in s and '\r' not in s
    return ';'.join('var message = "'+line+'";print(message)' for line in s[:-1].split('\n'))+'\n'
wrap={'tplwiki':encode,'meownone':meow}
labels={'tplwiki':['TPL','TPL scalar, function and table subset / CPython WASI']}
def register(reg):
    reg('tplwiki','python',['-B','/tools/atlas20c/tpl.py'],[
       ('var x = 21; table x = [3,4]; func x(n) = {return n * 2}; print(x(x))','42\n'),
       ('x=17; assert(x % 5 == 2); print(x + " bottles")','17 bottles\n'),
       ('table stuff = [1, 2, 3]; assert(stuff); print(stuff)','[1, 2, 3]\n'),
       (encode('hello; // world\nsecond\n'),'hello; // world\nsecond\n')
    ],'esolangs.org/w/index.php?title=TPL&oldid=101254')
