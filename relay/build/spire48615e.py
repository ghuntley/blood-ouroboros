def enc(s):
    assert '"' not in s
    return '[PROG][WRITE:"'+s.removesuffix('\n')+'"]'+('[GOTOPOS 1,2][WRITE:""]' if s.endswith('\n') else '')+'[ENDPROG]\n'
labels={'furscript':['FURscript','Independent display and cursor subset / CPython WASI']}
wrap={'furscript':enc}
checks=[('[PROG][BSTART][WRITE:"abc"][GOTOPOS 2,1][WRITE:"X"][END][ENDPROG]','aXc'),('[PROG][WRITE:"ABC"][GOTOPOS 3,2][WRITE:"DEF"][ENDPROG]','ABC\n  DEF'),(enc('ok\n'),'ok\n')]
def register(reg):
    reg('furscript','python',['-B','/tools/spire48615e/fur.py'],checks,'esolangs.org/w/index.php?title=FURscript&oldid=174844')
class Framed(str):pass
def relay(s):
    t=Framed(enc(s))
    t.original=s
    return t
wrap['furscript']=relay
def jisp(s):
    import laneprelude
    from goteamd import clean
    if not isinstance(s,Framed):return laneprelude.jisp(s)
    a,b=s.split(s.original)
    def clean(text):return chr(39)+"".join(chr(92)+"u%04x"%ord(c) for c in text)+chr(39)
    main=laneprelude.jisp(s.original)
    assert main.startswith('(std.out.puts ') and main.endswith(')\n')
    return '(std.out.puts (+ '+clean(a)+' (+ '+main[14:-2]+' '+clean(b)+')))\n'
