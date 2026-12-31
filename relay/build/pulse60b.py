def frame(s):
    return 'zoom Example { start meeting. '+s+' }\n'
def encode(s):
    assert s.isascii() and s.endswith('\n')
    escapes={n:'\\x%04x'%n for n in [*range(32),127]}
    escapes.update({34:'\\"',92:'\\\\'})
    return frame('std\'out@println("'+s[:-1].translate(escapes)+'").')
wrap={'lang2020':encode}
labels={'lang2020':['2020','Meeting blocks, chat and fixed-width integer subset / CPython WASI']}
controls=[
(frame("nyb x << 15. x << x + 2. std'out@println(x)."),'1\n'),
(frame("byte i << 3. while(i > 0) { std'out@println(i). i << i-1. }"),'3\n2\n1\n'),
(frame("chat s << \"A\\u0066C\". std'out@println(s[1])."),'B\n'),
(frame("byte x << 44. if (x[2] = 1) { std'out@println(x ^ 6). }"),'42\n'),
(encode('a"b\\x\nxx\n'),'a"b\\x\nxx\n')]
negative=frame("chat text << 9.")
def register(reg):
    reg('lang2020','python',['-B','/tools/pulse60b/lang2020.py'],controls,'esolangs.org/wiki/2020')
