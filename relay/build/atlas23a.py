import json
def encode(s):
    return 'vibe main\nyeet "vibez"\nslay main() {\n    vibez.spill_no_newline('+json.dumps(s,ensure_ascii=False)+')\n}\n'
wrap={'cursed':encode}
labels={'cursed':['Cursed','Independent CURSED statement interpreter / CPython WASI']}
def program(code):
    return 'vibe main\nyeet "vibez"\nslay main() {\n'+code+'\n}\n'
controls=[
 (program('sus x normie = 6 * 7\nready x > 40 { vibez.spill("Value:",x) } otherwise { vibez.spill(1) }'),'Value: 42\n'),
 (program('bestie i := 0; i < 6; i++ { ready i % 2 == 0 { vibez.spill_no_newline(i) } }'),'024'),
 (program('sus txt tea = "a"\nsus flag lit = cringe\nready flag { vibez.spill("bad") } otherwise { vibez.spill(txt + "bc") }'),'abc\n'),
 (encode('a\n"quoted"\\x\n'),'a\n"quoted"\\x\n')]
def register(reg):
    reg('cursed','python',['-B','/tools/atlas23a/cursed.py'],controls,'github.com/ghuntley/cursed/tree/ecda33d496e1562e0e02efb25b6936ad94e79b72')
