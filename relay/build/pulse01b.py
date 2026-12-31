def emit(s):
    token='Qzq'
    while token in s:token+='z'
    assert s.isascii()
    return 'state "'+s.replace('"',token)+'"\n'+token+' -> "\n'
wrap={'markovskiy':emit}
labels={'markovskiy':['Марковский','Independent ordered Markovskiy state rewriting / CPython WASI']}
controls=[('state "ABA"\nA -> XY\nYB -> !\n','X!XY'),('state "CC"\nC -> CC\n','CCCC'),('""\n_ -> Hello, World!\n','Hello, World!'),(emit('x"y\nzzz\n'),'x"y\nzzz\n')]
def register(reg):
    reg('markovskiy','python',['-B','/tools/pulse01b.py'],controls,'esolangs.org/w/index.php?oldid=156463')
