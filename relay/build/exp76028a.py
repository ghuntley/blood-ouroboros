import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, code, lang_k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1, lang_k
    res = Source(code)
    assert res.isascii() and res.count(D) == 1, lang_k
    res.raw = raw
    res.k = lang_k
    return res


def _esc_slet2(s):
    out = []
    for ch in s:
        if ch == '\\': out.append('\\\\')
        elif ch == '!': out.append('\\!')
        elif ch == '\n': out.append('\\n')
        elif ch == '\r': out.append('\\r')
        elif ch == '\t': out.append('\\t')
        else: out.append(ch)
    return ''.join(out)


def emit_slet2(raw):
    left, right = raw.split(D)
    code = (
        f'#t,"{_esc_slet2(left)}!,*t,c,[:>c!'
        f'#t,"{D}!,*t,c,[:>c!'
        f'#t,"{_esc_slet2(right)}!,*t,c,[:>c!'
    )
    return _make_source(raw, code, 'slet276028')


wrap = {
    'slet276028': emit_slet2,
}

SPECS = {
    'slet276028': (
        'SLet 2',
        'Symbolic prefix set/pair/fraction language (#v,val * ~ ? | & ^ _ = $ % < > +lvl ""! range ]) / CPython WASI',
        'esolangs.org/wiki/SLet_2',
        [
            # Control 1: Hello World string list + * iteration + escape
            ('#t,"Hello, World\\!\\n!,*t,c,[:>c!', 'Hello, World!\n'),
            # Control 2: Fibonacci sequence via range ]0,7,1 and +0 addition + ` number print
            ('#a,0,#b,1,*]0,7,1,i,[#c,+0,a,b,#a,b,#b,c,`a,:32!', '1 1 2 3 5 8 13 '),
            # Control 3: Sets | union, & intersection, ? filter, () comment, = size, Knuth +2 power
            ('#a,|1,2,3,4!,#b,|3,4,5,6!,#s,&a,b!,(keep x!=3)#f,?s,x,+0,x,-3,`=f,:44,`+2,2,+0,2,3', '1,32'),
            # Control 4: Round-trip table emission with !, \, quotes, newlines
            (emit_slet2('a!b\\c"d\n__INSERT_TABLE__').replace(D, 'Z'), 'a!b\\c"d\nZ'),
        ],
        '/0',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp76028a.py', k], tests, ref)


def js_wrap(t):
    assert t.count(D) == 1
    slot = '@@EXP76028_SLOT@@'
    while slot in t:
        slot = '@' + slot + '@'
    body = t.replace(D, slot)
    return (
        f'const d = {json.dumps(D)};\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = '@@EXP76028_SLOT@@'
    while slot in t:
        slot = '@' + slot + '@'
    body = t.replace(D, slot)
    return (
        f'd = {json.dumps(D)}\n'
        f'print({json.dumps(body)}.replace({json.dumps(slot)}, d), end="")\n'
    )
