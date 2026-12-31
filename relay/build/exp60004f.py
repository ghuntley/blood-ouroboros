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

def _emit_chunk(s):
    cmds = []
    buf = []
    def flush():
        if buf:
            txt = ''.join(buf).replace("'", "''")
            cmds.append("write('" + txt + "');")
            buf.clear()
    for ch in s:
        o = ord(ch)
        if ch == '\n':
            flush()
            cmds.append('writeln;')
        elif 32 <= o <= 126:
            buf.append(ch)
            if len(buf) >= 8192:
                flush()
        else:
            flush()
            cmds.append('write(chr(%d));' % o)
    flush()
    return ''.join(cmds)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    body = _emit_chunk(left) + "write('" + D + "');" + _emit_chunk(right)
    prog = 'program Relay;\nbegin\n' + body + '\nend.\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'pasro60004': ['PASRO', 'PASRO (Pascal for Robots: vect/rotation/frame kinematics, move, Pascal procedures) / QuickJS WASI'],
}

wrap = {'pasro60004': emit}

tests = {
    'pasro60004': [
        (
            'program VecTest;\nvar u, v, w: vect;\nbegin\n  u := makevector(1, 0, 0);\n  v := makevector(0, 1, 0);\n  w := vcross(u, v);\n  writeln(w);\nend.\n',
            '(0,0,1)\n',
        ),
        (
            'program RobotArm;\nvar p: vect; r: rotation; f1, f2: frame;\nbegin\n  p := makevector(10, 0, 0);\n  r := makerotation(makevector(0, 0, 1), 90);\n  f1 := makeframe(p, r);\n  f2 := makeframe(makevector(5, 0, 0), makerotation(makevector(0, 0, 1), 0));\n  move(transframe(f1, f2));\n  write(fpos(where));\nend.\n',
            '(10,5,0)',
        ),
        (
            'program Rec;\nfunction fact(n: integer): integer;\nbegin\n  if n <= 1 then fact := 1 else fact := n * fact(n - 1);\nend;\nbegin\n  write(fact(6));\nend.\n',
            '720',
        ),
        (
            "program LoopMsg;\nvar i, s: integer;\nbegin\n  s := 0;\n  for i := 1 to 4 do s := s + i;\n  if s = 10 then write('PASRO'' ', 'ok') else write('bad');\nend.\n",
            "PASRO' ok",
        ),
    ],
}

bad = {
    'pasro60004': 'program Bad;\nbegin\n  write(missing_var);\nend.\n',
}

def register(reg):
    reg(
        'pasro60004',
        'qjs',
        ['--std', '--script', '/tools/exp60004f_pasro60004.js'],
        tests['pasro60004'],
        'pldb.io/concepts/pasro.html',
    )
