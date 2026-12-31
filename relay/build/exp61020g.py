import json

D = '__INSERT_TABLE__'
K = 'dribble61020'
REF = 'pldb.io/concepts/dribble.html'

class Source(str):
    pass

def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o == 0:
            out.append('\\0')
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    return ''.join(out)

def _emit_chunks(s):
    return [f'emit "{_esc(s[i:i + 65536])}";' for i in range(0, len(s), 65536)]

def emit_dribble(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'emit <<<{D}>>>;'] + _emit_chunks(post)
    src = Source(' '.join(stmts) + '\n')
    src.raw = raw
    return src

labels = {
    K: ['Dribble', 'van Riemsdijk, van der Hoek & Meyer 2003 cognitive agent language with beliefs, goals, goal rules and PR rules / CPython WASI'],
}

wrap = {K: emit_dribble}

tests = [
    (
        'beliefs { on(a, b); clear(a); clear(c); }\n'
        'goals { on(a, c); }\n'
        'actions {\n'
        '  move(X, Y, Z) : pre { on(X, Y); clear(X); clear(Z); } del { on(X, Y); clear(Z); } add { on(X, Z); clear(Y); };\n'
        '}\n'
        'goal_rules {\n'
        '  G(on(X, Z)) & B(on(X, Y) & clear(X) & clear(Z)) --> move(X, Y, Z); print(moved, X, to, Z);\n'
        '}\n',
        'moved a to c\n',
    ),
    (
        'beliefs { on(b, a); clear(b); clear(c); table(t); }\n'
        'goals { on(a, c); }\n'
        'actions {\n'
        '  put_table(B, A) : pre { on(B, A); clear(B); } del { on(B, A); } add { on(B, t); clear(A); };\n'
        '  stack(A, C) : pre { on(A, t); clear(A); clear(C); } del { clear(C); on(A, t); } add { on(A, C); };\n'
        '}\n'
        'beliefs { on(a, t); }\n'
        'goal_rules {\n'
        '  G(on(X, Z)) & B(on(Top, X) & clear(Top) & clear(Z)) --> unstack_then(Top, X, Z);\n'
        '}\n'
        'pr_rules {\n'
        '  unstack_then(Top, X, Z) <- clear(Top) | put_table(Top, X); stack(X, Z); print(done, X, Z);\n'
        '}\n',
        'done a c\n',
    ),
    (
        'beliefs { at(bot, room1); key(room1); locked(door); }\n'
        'goals { has_key(bot); unlocked(door); }\n'
        'actions {\n'
        '  pickup(R) : pre { at(bot, R); key(R); } del { key(R); } add { has_key(bot); };\n'
        '  unlock(D) : pre { has_key(bot); locked(D); } del { locked(D); } add { unlocked(D); };\n'
        '}\n'
        'goal_rules {\n'
        '  G(has_key(bot)) & B(at(bot, R) & key(R)) --> pickup(R); print(got_key);\n'
        '  G(unlocked(D)) & B(has_key(bot) & locked(D)) --> unlock(D); print(opened, D);\n'
        '}\n',
        'got_key\nopened door\n',
    ),
]

bad = {
    K: [
        'goals { impossible(x); }',
        'beliefs { a(1); } actions { go() : pre { missing(1); } del {} add {}; } goals { g(); } goal_rules { G(g()) & B(a(1)) --> go(); }',
        'beliefs { broken(',
    ]
}

def register(reg):
    reg(K, 'python', ['-B', '/tools/exp61020b.py', K], tests, REF)

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"const d = '{D}';\nstd.out.puts({body}.replaceAll({json.dumps(mark)}, d));\n"

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"
