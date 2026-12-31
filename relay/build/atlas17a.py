def reference(s):
    assert '\r' not in s
    # Use a genuine reference to an earlier character if the static prefix repeats.
    encoded = s.replace('\\', '\\\\').replace('[', '\\[')
    prefix = encoded.partition('__INSERT_TABLE__')[0]
    seen = {}
    for i,c in enumerate(prefix):
        if c in '[]\\':break
        if c in seen:
            p = seen[c]
            return encoded[:i]+f'[{p}~{p}]'+encoded[i+1:]
        seen[c] = i+1
    return encoded
wrap={'reference':reference}
labels={'reference':['Reference','None1 / CPython WASI']}
def register(reg):
    reg('reference','python',['-B','/tools/atlas17a/main.py'],[
        ('[1~5]', '[1~5]'),
        ('abc[2~3]x[1~2]', 'abcbcxab'),
        ('x\ry[1~2]\\[2~3][bad]', 'xyxy[2~3][bad]'),
        (reference('hello [1~5]\\\n'),'hello [1~5]\\\n')
    ],'esolangs.org/w/index.php?title=Reference&oldid=184248')
