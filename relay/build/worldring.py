"""Independent subset of Ring 1.23.0, using its first syntax style."""
def ring(s):
    if not s.isascii(): raise ValueError("Ring emitter requires ASCII")
    return 'see "'+s.replace('"','"\nsee char(34)\nsee "')+'"\n'
wrap={'ring':ring}
labels={'ring':['Ring','Ring 1.23 subset / CPython WASI']}
def register(reg):
    reg('ring','python',['-B','/tools/worldring/ring.py'],[
        ('X = 6\nsee x * 7\n','42'),
        ('for n = 1 to 3\n See n*n\nnext\n','149'),
        ('see "A" + char(34) + "B"\nsee char(10)\n','A"B\n'),
        ('s = 0\nfor i = 1 to 4\ns=s+i\nnext\nsee s\n','10')],
        'ring-lang.github.io/doc1.23/getting_started.html')
