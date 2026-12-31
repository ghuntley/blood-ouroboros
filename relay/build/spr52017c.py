wrap={}
labels={'swap17': ['StackSwap', 'Dual return stacks and little-endian bit output / CPython WASI']}
controls=[('main: out1 out0 out0 out0 out0 out0 out1 out0', 'A'), ('a: out1 out0 out0 out0 out0 out1 out1 out0\nx: a a\nmain: x x', 'aaaa'), ('a: out0 out1 out0 out1 out1 out1 out1 out0 §\nmain: a a', 'z'), ('a: out1 out0\nmain: a a a a', 'U')]
bad=['main: missing', 'main: out1']
def register(reg):
    reg('swap17',"python",["-B","/tools/spr52017c/main.py"],controls,'esolangs.org/w/index.php?title=StackSwap&oldid=148957')
