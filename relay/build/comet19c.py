import json
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return 'onflag { say '+json.dumps(s[:-1])+'; }\n'
wrap={'goboscript':encode}
labels={'goboscript':['Goboscript','Single-sprite onflag interpreter / CPython WASI']}
controls=[
 ('onflag { n = 6; repeat 3 { n = n * 2; } say n; }','48\n'),
 ('var n = 6; onflag { if n > 5 { say "Hi " & n; } else { say "no"; } }','Hi 6\n'),
 ('onflag { n = 1; repeat 3 { say n; n = n + 1; } }','1\n2\n3\n'),
 (encode('Hi "there"\\example\n'),'Hi "there"\\example\n')]
reject='onflag { say 2 + ; }'
def register(reg):reg('goboscript','python',['-B','/tools/comet19c/gobo.py'],controls,'aspizu.github.io/goboscript/language/control-flow/')
