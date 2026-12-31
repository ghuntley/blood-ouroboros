wrap={}
labels={'deja17': ['Déjà Vu', 'Local variables, prefix expressions and text output / CPython WASI']}
controls=[('!print "Hello world!"', 'Hello world!\n'), ('local :s "world"\nset :s concat( "hello " s )\n!print\\ s', 'hello world'), ('!. count "the three truths" "th"', '3\n'), ('!. * 6 7', '42\n')]
bad=['!print missing', 'set :x "foo"']
def register(reg):
    reg('deja17',"python",["-B","/tools/spr52017g/main.py"],controls,'rosettacode.org/w/index.php?title=String_concatenation&oldid=422845')
