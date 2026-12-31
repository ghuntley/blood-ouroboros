import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    return json.dumps(s, ensure_ascii=True)


def _slot(s):
    tok = '@TBL@'
    while tok in s:
        tok = '@' + tok + '@'
    return tok


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"const d = {json.dumps(D)};\nstd.out.puts({tpl}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"d = {json.dumps(D)}\nprint({tpl}.replace({json.dumps(slot)}, d), end='')\n"


def emit_eq(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'class Emit:\nfunc main {{\n  print({_qstr(left)} + "{D}" + {_qstr(right)})\n}}\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_fasttrack(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'Print {_qstr(left)} + "{D}" + {_qstr(right)}\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_fluxlang(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(
        f'source Main => Sink;\n'
        f'source Main() {{ emit({_qstr(left)} + "{D}" + {_qstr(right)}); }}\n'
        f'node Sink(x) {{ print(x); }}\n'
    )
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def emit_frl(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    res = Source(f'(PRINC {_qstr(left)})\n(PRINC "{D}")\n(PRINC {_qstr(right)})\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


labels = {
    'eq61024': ['EQ', 'Eqela C-family OOP language (class, ctor, func, var..as, for/if) / QuickJS'],
    'fasttrack61024': ['FastTrack Scripting Host', 'FastTrack Automation Studio scripting (SetVar, If/End If, Loop/End Loop, interpolation) / QuickJS'],
    'fluxlang61024': ['flux-lang', '2006 UMass Burns et al. server dataflow coordination language (source => node) / QuickJS'],
    'frl61024': ['FRL', '1977 MIT Roberts & Goldstein Frame Representation Language (FCREATE, FPUT, FGET, AKO, daemons) / QuickJS'],
}

tests = {
    'eq61024': [
        (
            'class Calc:\n'
            'func calculateTotal(price as int, quantity as int) as int {\n'
            '  var subtotal = price * quantity\n'
            '  if subtotal > 100 {\n'
            '    subtotal = subtotal - 10\n'
            '  }\n'
            '  return subtotal\n'
            '}\n'
            'func main {\n'
            '  print(calculateTotal(25, 5))\n'
            '}\n',
            '115',
        ),
        (
            'class LoopTest:\n'
            'var acc as int = 0\n'
            'ctor {\n'
            '  acc = 2\n'
            '}\n'
            'func main {\n'
            '  var items = [ 3, 5, 7 ]\n'
            '  for(var i = 0; i < capsule.length(items); i++) {\n'
            '    acc = acc + items[i]\n'
            '  }\n'
            '  println(acc)\n'
            '}\n',
            '17\n',
        ),
        (
            'class Fib:\n'
            'func fib(n as int) as int {\n'
            '  if n <= 1 { return n }\n'
            '  return fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'func main {\n'
            '  print(fib(7))\n'
            '}\n',
            '13',
        ),
    ],
    'fasttrack61024': [
        (
            'SetVar Name, "FastTrack"\n'
            'If [StrLen [Var Name]] > 5 Then\n'
            '  Print "Hi [Var Name]!"\n'
            'Else\n'
            '  Print "Short"\n'
            'End If\n',
            'Hi FastTrack!',
        ),
        (
            'SetVar Sum, 0\n'
            'Loop I, [Range 1, 5]\n'
            '  SetVar Sum, [Add [Var Sum], [Var I]]\n'
            'End Loop\n'
            'ShowMessage [$Sum]\n',
            '15\n',
        ),
        (
            'Loop Word, [List "alpha", "beta"]\n'
            '  Print [Upper [Var Word]], "|"\n'
            'End Loop\n',
            'ALPHA |BETA |',
        ),
    ],
    'fluxlang61024': [
        (
            'source Listen => Parse => Respond;\n'
            'source Listen() {\n'
            '  emit(6);\n'
            '}\n'
            'node Parse(n) {\n'
            '  let v = n * 7;\n'
            '  emit(v);\n'
            '}\n'
            'node Respond(x) {\n'
            '  print(str("val=", x));\n'
            '}\n',
            'val=42',
        ),
        (
            'source In => Router;\n'
            'node Router => Fast | Slow;\n'
            'source In() {\n'
            '  emit(3);\n'
            '}\n'
            'node Fast(n) {\n'
            '  if (n < 5) { print("F"); }\n'
            '}\n'
            'node Slow(n) {\n'
            '  if (n >= 5) { print("S"); }\n'
            '}\n',
            'F',
        ),
        (
            'abstract Flow = Gen => Double => Out;\n'
            'source Gen() { emit(10); }\n'
            'node Double(x) { emit(x + x); }\n'
            'node Out(x) { print(x); }\n',
            '20',
        ),
    ],
    'frl61024': [
        (
            "(FCREATE 'VEHICLE)\n"
            "(FPUT 'VEHICLE 'WHEELS '$DEFAULT 4)\n"
            "(FCREATE 'CAR)\n"
            "(FPUT 'CAR 'AKO '$VALUE 'VEHICLE)\n"
            "(PRINC (FGET 'CAR 'WHEELS '$VALUE))\n",
            '4',
        ),
        (
            "(FCREATE 'EVENT)\n"
            "(FPUT 'EVENT 'TEMP '$IF-ADDED '(PRINC \"ALERT:\"))\n"
            "(FCREATE 'SENSOR)\n"
            "(FPUT 'SENSOR 'AKO '$VALUE 'EVENT)\n"
            "(FPUT 'SENSOR 'TEMP '$VALUE 99)\n"
            "(PRINC (FGET 'SENSOR 'TEMP '$VALUE))\n",
            'ALERT:99',
        ),
        (
            "(FCREATE 'NODE)\n"
            "(FPUT 'NODE 'VAL '$VALUE 10)\n"
            "(FPUT 'NODE 'VAL '$VALUE 42)\n"
            "(FREMOVE 'NODE 'VAL '$VALUE 42)\n"
            "(PRINC (FGET 'NODE 'VAL '$VALUE))\n"
            "(TERPRI)\n",
            '10\n',
        ),
    ],
}

bad = {
    'eq61024': ['class A:\nfunc nope {}', 'class A:\nfunc main { print(missing) }'],
    'fasttrack61024': ['If 1 = 1 Then\nPrint "unclosed"', 'Print [Var missing_var]'],
    'fluxlang61024': ['node Orphan(x) { print(x); }', 'source A => B; source A() { emit(1); }'],
    'frl61024': ["(FGET 'MISSING 'SLOT '$VALUE)", "(FCREATE 'A"],
}

refs = {
    'eq61024': 'eqdn.tech',
    'fasttrack61024': 'en.wikipedia.org/wiki/FastTrack_Scripting_Host',
    'fluxlang61024': 'usenix.org/legacy/event/usenix06/tech/full_papers/burns/burns_html/flux-usenix-06.html',
    'frl61024': 'dspace.mit.edu/handle/1721.1/5768',
}

wrap = {
    'eq61024': emit_eq,
    'fasttrack61024': emit_fasttrack,
    'fluxlang61024': emit_fluxlang,
    'frl61024': emit_frl,
}


def register(reg):
    for k in labels:
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp61024b_{k}.js'], tests[k], refs[k])
