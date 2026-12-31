import json
def encode(s):
    return '#raw('+json.dumps(s,ensure_ascii=False)+')\n'
wrap={'typst':encode}
labels={'typst':['Typst','Local Typst scripting and text content subset / CPython WASI']}
controls=[
 ('#let scale(x) = x * 7;#scale(6)','42'),
 ('#for i in range(1, 5) [#(i * i)]','14916'),
 ('#let greeting = "Hi";#if 3 > 1 [#greeting!] else [no]','Hi!'),
 ('#for x in (2, 4, 6) [#(x + 1)]','357'),
 (encode('a\\b"c\nX\n'),'a\\b"c\nX\n')]
bad='#let f(x) = x + 2;#f()'
def register(reg):
 reg('typst','python',['-B','/tools/nova20b.py'],controls,'typst.app/docs/reference/scripting/')
