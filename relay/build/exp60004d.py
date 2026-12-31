D = '__INSERT_TABLE__'

class Source(str):
    pass

def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag

def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"

def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"

def _escape_obj_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = []
    for i in range(0, len(left), 8192):
        parts.append('"' + _escape_obj_str(left[i:i+8192]) + '"')
    parts.append('"' + D + '"')
    for i in range(0, len(right), 8192):
        parts.append('"' + _escape_obj_str(right[i:i+8192]) + '"')
    prog = (
        'obj RELAY is\n'
        '  pr STRING .\n'
        '  op out : -> String .\n'
        '  eq out = ' + ' ++ '.join(parts) + ' .\n'
        'endo\n'
        'red out .\n'
    )
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'obj260004': ['OBJ2', 'Goguen et al. OBJ2 order-sorted algebraic specification & equational rewriting / CPython WASI'],
}

wrap = {'obj260004': emit}

tests = {
    'obj260004': [
        (
            'obj PEANO is\n  sort Nat .\n  op 0 : -> Nat .\n  op s_ : Nat -> Nat .\n  op _+_ : Nat Nat -> Nat .\n  vars M N : Nat .\n  eq M + 0 = M .\n  eq M + s N = s(M + N) .\nendo\nred s(0) + s(s(0)) .\n',
            's(s(s(0)))',
        ),
        (
            'obj STACK is\n  sorts Stack Element .\n  pr NAT .\n  op empty : -> Stack .\n  op push : Nat Stack -> Stack .\n  op top : Stack -> Nat .\n  op pop : Stack -> Stack .\n  var X : Nat .\n  var S : Stack .\n  eq top(push(X, S)) = X .\n  eq pop(push(X, S)) = S .\nendo\nred top(pop(push(10, push(42, empty)))) .\n',
            '42',
        ),
        (
            'obj FACT is\n  pr NAT .\n  pr BOOL .\n  op f : Nat -> Nat .\n  var N : Nat .\n  ceq f(N) = 1 if N <= 1 .\n  ceq f(N) = N * f(N - 1) if N > 1 .\nendo\nred f(5) .\n',
            '120',
        ),
        (
            'obj MSG is\n  pr STRING .\n  op greet : String -> String .\n  var S : String .\n  eq greet(S) = "OBJ2:" ++ S .\nendo\nred greet("ok") .\n',
            'OBJ2:ok',
        ),
    ],
}

bad = {
    'obj260004': 'obj BAD is\n  sort Nat .\nendo\nred unknownOp(1) .\n',
}

def register(reg):
    reg(
        'obj260004',
        'python',
        ['-B', '/tools/exp60004d.py', 'obj260004'],
        tests['obj260004'],
        'en.wikipedia.org/wiki/OBJ2',
    )
