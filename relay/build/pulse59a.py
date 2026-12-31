def program(body):
    return 'DL Start\n'+body+'\nDL End\n'
def dl(s):
    assert s.isascii() and '\r' not in s and '\0' not in s
    lines=[]
    for i,row in enumerate(s.split('\n')):
        if i:lines.append('NL()')
        for j,part in enumerate(row.split('@')):
            if j:lines.append('say(@)')
            if part:lines.append('say('+part+')')
    return program('\n'.join(lines))
wrap={'dl':dl}
labels={'dl':['DL','Typed variables, labels and control flow / CPython WASI']}
tests=[
 (program('Var Integer @n\n@n = 6\n@n = Mul(@n,7)\nsay(@n)'),'42'),
 (program('Var Integer @x\nFor(4)\n@x = #@x+1\nIf(#@x>2)\nsay(@x)\n###\n$$$'),'34'),
 (program('Var Integer @n\n@n = 3\nTag(@next)\nsay(@n)\n@n = Sub(@n,1)\nIfNot(Cmp(@n,0))\nGoto(@next)\n###'),'321'),
 (program('Var String @word\n@word = abcdef\n@word = SubStr(@word,2,3)\nsay(@word)'),'cde'),
 (dl('@x) = \\"x"\n\nmore'),'@x) = \\"x"\n\nmore')]
def register(reg):
    reg('dl','python',['-B','/tools/pulse59a/dl.py'],tests,'esolangs.org/w/index.php?title=DL&oldid=54969')
