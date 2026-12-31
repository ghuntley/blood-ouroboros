"""exp68001a: Hexafunge (from exp680/part01.csv)."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'hexafunge68001': ['Hexafunge', 'Hexagonal-grid 2D Funge-family esolang with main stack, control stack, box register, 60-degree turns and P/A dump ops / CPython WASI'],
}

refs = {
    'hexafunge68001': 'esolangs.org/wiki/Hexafunge',
}

tests = {
    'hexafunge68001': [
        (
            '" ! d l r o W   , o l l e H " P @',
            'Hello, World!',
        ),
        (
            # Compute (2^5) + (9 - 3 + 1) = 39 using swap (\), ctrl stack (: / ;) and box (F / I / H)
            '2 5 ^ : 3 9 \\ - F I H ; + . @',
            '39',
        ),
        (
            # 7*3=21 stored in box, conditional '0 ?' turns 60deg CW (east -> SE) to row 1 col 11 '> H . @'
            '7 3 * F 0 ? > 9 . @\n'
            '           > H . @\n',
            '21',
        ),
        (
            # Arithmetic + repeat 'r' + ASCII stack dump 'P'
            '9 9 * 9 + 4 + 3 r P @',
            '^^^',
        ),
    ],
}

bad = {
    'hexafunge68001': [
        '. @',
        '5 0 / @',
        '"unterminated',
    ],
}


def _make_source(raw, code, lang_key):
    s = Source(code)
    s.raw = raw
    s.k = lang_key
    return s


def _encode_chunk(chunk):
    tokens = []
    i = len(chunk) - 1
    while i >= 0:
        c = chunk[i]
        if c == '\n':
            tokens.extend(['5', '2', '*'])
            i -= 1
        elif c == '\r':
            tokens.extend(['7', '2', '*', '1', '-'])
            i -= 1
        elif c == '"':
            tokens.extend(['9', '4', '*', '2', '-'])
            i -= 1
        else:
            j = i
            while j >= 0 and chunk[j] not in ('\n', '\r', '"'):
                j -= 1
            seg = chunk[j + 1 : i + 1]
            tokens.append('"')
            tokens.extend(reversed(seg))
            tokens.append('"')
            i = j
    tokens.append('P')
    return tokens


def _encode_text_tokens(raw):
    toks = []
    for pos in range(0, len(raw), 8192):
        toks.extend(_encode_chunk(raw[pos : pos + 8192]))
    return toks


def emit_hexafunge(raw):
    if D in raw:
        assert raw.count(D) == 1
        pre, post = raw.split(D, 1)
        parts = []
        if pre:
            parts.append(' '.join(_encode_text_tokens(pre)))
        parts.append(D)
        if post:
            parts.append(' '.join(_encode_text_tokens(post)))
        parts.append('@\n')
        return _make_source(raw, ' '.join(parts), 'hexafunge68001')
    if not raw:
        return _make_source(raw, '@', 'hexafunge68001')
    toks = _encode_text_tokens(raw)
    toks.append('@')
    return _make_source(raw, ' '.join(toks), 'hexafunge68001')


wrap = {
    'hexafunge68001': emit_hexafunge,
}


def dyn(d, k=''):
    return ' '.join(_encode_text_tokens(d)) if d else 'P'


def _split_chunks_js(s, n=4096):
    return [s[i : i + n] for i in range(0, len(s), n)] if s else ['']


def js_wrap(t):
    import json
    assert D in t
    idx = t.index(D)
    pre, post = t[:idx], t[idx + len(D) :]
    pre_expr = '+'.join(json.dumps(c) for c in _split_chunks_js(pre))
    post_expr = '+'.join(json.dumps(c) for c in _split_chunks_js(post))
    enc = (
        '(function(s){'
        'if(!s)return"";'
        'var out=[];'
        'for(var p=0;p<s.length;p+=8192){'
        'var ch=s.slice(p,p+8192),tok=[],i=ch.length-1;'
        'while(i>=0){'
        'var c=ch[i];'
        'if(c==="\\n"){tok.push("5","2","*");i--;}'
        'else if(c==="\\r"){tok.push("7","2","*","1","-");i--;}'
        'else if(c===\'"\'){tok.push("9","4","*","2","-");i--;}'
        'else{var j=i;while(j>=0&&ch[j]!=="\\n"&&ch[j]!=="\\r"&&ch[j]!==\'"\')j--;'
        'tok.push(\'"\');for(var q=i;q>j;q--)tok.push(ch[q]);tok.push(\'"\');i=j;}'
        '}'
        'tok.push("P");out.push(tok.join(" "));'
        '}return out.join(" ");})(t)'
    )
    return f'(({pre_expr})+{enc}+({post_expr}))'


def py_wrap(t):
    assert D in t
    idx = t.index(D)
    pre, post = t[:idx], t[idx + len(D) :]
    enc = (
        "(lambda s: '' if not s else ' '.join("
        "[' '.join("
        "[x for k in range(len(s[p:p+8192])-1, -1, -1) for x in ("
        "['5','2','*'] if s[p+k]=='\\n' else "
        "['7','2','*','1','-'] if s[p+k]=='\\r' else "
        "['9','4','*','2','-'] if s[p+k]=='\"' else "
        "(['\"'] if k==len(s[p:p+8192])-1 or s[p+k+1] in '\\n\\r\"' else []) + [s[p+k]] + "
        "(['\"'] if k==0 or s[p+k-1] in '\\n\\r\"' else [])"
        ")] + ['P']) for p in range(0, len(s), 8192)]))(t)"
    )
    return f'({pre!r}+{enc}+{post!r})'


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp68001a.py', k], tests[k], refs[k])
