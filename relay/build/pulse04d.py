def sharpscript(s):
    import re
    first=re.match('[a-z]+',s)
    assert first and '{{' not in s
    return "{{ '"+first[0].upper()+"' |> lower |> raw }}"+s[first.end():]
wrap={'sharpscript':sharpscript}
labels={'sharpscript':['sharpscript','Independent ServiceStack #Script HTML expressions and block renderer / CPython WASI']}
controls=[
("{{ 'abcdef' |> substring(1,3) |> upper }}","BCD"),
("{{#each [4,5,6]}}{{index + 1}}={{it * 2}} {{/each}}","1=8 2=10 3=12 "),
("{{#if 3 > 5}}no{{else}}yes{{/if}}","yes"),
("{{ 'a<b' }} {{ 'a<b' |> raw }}","a&lt;b a<b"),
(sharpscript("hello!\n"),"hello!\n")]
def register(reg):
    reg('sharpscript','python',['-B','/tools/pulse04d/main.py'],controls,'sharpscript.net/docs/default-scripts')
