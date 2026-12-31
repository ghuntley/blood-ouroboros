wrap={}
labels={'esopyivy': ['EsoPy Framework', 'Default variables, expressions and branches / CPython WASI']}
controls=[('v = "hello"\nPRINT v\nEND', 'hello\n'), ('a = 6\nb = a * 7\nPRINT b\nEND', '42\n'), ('i = 3\nPRINT i\ni = i - 1\nGOIF 6 i\nGOTO 2\nEND', '3\n2\n1\n')]
bad=['PRINT absent\nEND', 'GOTO 99']
def register(reg):
    reg('esopyivy',"python",["-B","/tools/ivy50617f/main.py"],controls,'esolangs.org/w/index.php?title=EsoPy_Framework&oldid=125417')
