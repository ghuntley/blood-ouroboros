import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(code, raw, k):
    assert raw.isascii() and raw.count(D) == 1
    out = Source(code)
    out.raw = raw
    out.k = k
    assert out.isascii() and out.count(D) == 1
    return out


def _esc_c(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def _esc_vyx(s):
    return _esc_c(s).replace('$', '\\$')


# ---------------------------------------------------------------------------
# cupscript (https://github.com/Fus3n/cupscript)
# ---------------------------------------------------------------------------

def emit_cupscript(raw):
    if not raw.endswith('\n'):
        raise ValueError('cupscript print() requires a trailing LF')
    left, right = raw[:-1].split(D)
    parts = []
    if left:
        parts.append('"' + _esc_c(left) + '"')
    parts.append('"' + D + '"')
    if right:
        parts.append('"' + _esc_c(right) + '"')
    code = 'print(' + ' + '.join(parts) + ')\n'
    return _make_source(code, raw, 'cupscript81006')


# ---------------------------------------------------------------------------
# ariannamethod.ai (https://github.com/ariannamethod/ariannamethod.ai)
# ---------------------------------------------------------------------------

def emit_arianna(raw):
    if not raw.endswith('\n'):
        raise ValueError('AML PRINT requires a trailing LF')
    left, right = raw[:-1].split(D)
    expr = f'"{D}"'
    if right:
        expr = f'text_concat({expr}, "{_esc_c(right)}")'
    if left:
        expr = f'text_concat("{_esc_c(left)}", {expr})'
    code = f'PRINT {expr}\n'
    return _make_source(code, raw, 'arianna81006')


# ---------------------------------------------------------------------------
# vyx (https://github.com/vyx-lang/vyx)
# ---------------------------------------------------------------------------

def emit_vyx(raw):
    left, right = raw.split(D)
    lines = ['module app;', 'fn main() -> i32 {']
    if left:
        lines.append(f'    print("{_esc_vyx(left)}");')
    lines.append(f'    print("{D}");')
    if right:
        lines.append(f'    print("{_esc_vyx(right)}");')
    lines.append('    return 0;')
    lines.append('}')
    return _make_source('\n'.join(lines) + '\n', raw, 'vyx81006')


# ---------------------------------------------------------------------------
# brocoli (https://github.com/jahan-addison/brocoli)
# ---------------------------------------------------------------------------

def emit_brocoli(raw):
    left, right = raw.split(D)
    lines = ['main() {']
    if left:
        lines.append(f'  print("{_esc_c(left)}");')
    lines.append(f'  print("{D}");')
    if right:
        lines.append(f'  print("{_esc_c(right)}");')
    lines.append('}')
    return _make_source('\n'.join(lines) + '\n', raw, 'brocoli81006')


# ---------------------------------------------------------------------------
# nori.ni (https://github.com/aquaslvt/nori.ni)
# ---------------------------------------------------------------------------

def _norini_byte(b):
    if b == 39:
        return '3D*.'
    if b <= 15:
        return f'{b:X}.'
    q, r = divmod(b, 15)
    if q <= 15:
        return f'F{q:X}*{r:X}+.' if r else f'F{q:X}*.'
    return f'FF*{b - 225:X}+.'


def _norini_chunk(s):
    out = []
    run = []

    def flush():
        if run:
            out.append("'" + ''.join(run) + "'O")
            run.clear()

    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126 and ch != "'":
            run.append(ch)
        else:
            flush()
            out.append(_norini_byte(o))
    flush()
    return ''.join(out)


def emit_norini(raw):
    left, right = raw.split(D)
    code = '>' + _norini_chunk(left) + "'" + D + "'O" + _norini_chunk(right) + ';'
    return _make_source(code, raw, 'norini81006')


# ---------------------------------------------------------------------------
# Host wrappers (js_wrap / py_wrap)
# ---------------------------------------------------------------------------

def _unused_tag(s):
    i = 0
    while f'@@T{i}@@' in s:
        i += 1
    return f'@@T{i}@@'


def _detect_k(t):
    k = getattr(t, 'k', None)
    if k in labels:
        return k
    if t.startswith('>') and t.endswith(';'):
        return 'norini81006'
    if t.startswith('module app;\nfn main()'):
        return 'vyx81006'
    if t.startswith('main() {\n'):
        return 'brocoli81006'
    if t.startswith('PRINT '):
        return 'arianna81006'
    if t.startswith('print('):
        return 'cupscript81006'
    raise ValueError('Cannot detect language key from wrapped source')


def js_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    k = _detect_k(t)
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    if k == 'norini81006':
        return (
            f"const d = '{D}';\n"
            "const enc = (d.indexOf(\"'\") === -1 && !/[\\x00-\\x1f\\x7f]/.test(d))\n"
            "  ? d\n"
            "  : Array.from(d, c => {\n"
            "      const o = c.charCodeAt(0);\n"
            "      if (o >= 32 && o <= 126 && o !== 39) return c;\n"
            "      if (o === 39) return \"'O3D*.'\";\n"
            "      const q = (o / 15) | 0, r = o % 15;\n"
            "      const lit = o <= 15 ? o.toString(16).toUpperCase() + '.' : (q <= 15 ? 'F' + q.toString(16).toUpperCase() + '*' + (r ? r.toString(16).toUpperCase() + '+' : '') + '.' : 'FF*' + (o - 225).toString(16).toUpperCase() + '+.');\n"
            "      return \"'O\" + lit + \"'\";\n"
            "    }).join('');\n"
            f"std.out.puts({json.dumps(body)}.split({json.dumps(tag)}).join(enc));\n"
        )
    if k == 'vyx81006':
        return (
            f"const d = '{D}';\n"
            "const enc = (d.indexOf('\\\\') === -1 && d.indexOf('\"') === -1 && d.indexOf('${') === -1 && d.indexOf('\\n') === -1 && d.indexOf('\\r') === -1 && d.indexOf('\\t') === -1)\n"
            "  ? d\n"
            "  : d.split('\\\\').join('\\\\\\\\').split('\"').join('\\\\\"').split('\\n').join('\\\\n').split('\\r').join('\\\\r').split('\\t').join('\\\\t').split('${').join('\\\\${');\n"
            f"std.out.puts({json.dumps(body)}.split({json.dumps(tag)}).join(enc));\n"
        )
    return (
        f"const d = '{D}';\n"
        "const enc = (d.indexOf('\\\\') === -1 && d.indexOf('\"') === -1 && d.indexOf('\\n') === -1 && d.indexOf('\\r') === -1 && d.indexOf('\\t') === -1)\n"
        "  ? d\n"
        "  : d.split('\\\\').join('\\\\\\\\').split('\"').join('\\\\\"').split('\\n').join('\\\\n').split('\\r').join('\\\\r').split('\\t').join('\\\\t');\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(tag)}).join(enc));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    k = _detect_k(t)
    tag = _unused_tag(t)
    body = t.replace(D, tag)
    if k == 'norini81006':
        return (
            f"d = '{D}'\n"
            "if \"'\" not in d and all(32 <= ord(c) <= 126 for c in d):\n"
            "    enc = d\n"
            "else:\n"
            "    parts = []\n"
            "    for c in d:\n"
            "        o = ord(c)\n"
            "        if 32 <= o <= 126 and o != 39:\n"
            "            parts.append(c)\n"
            "        elif o == 39:\n"
            "            parts.append(\"'O3D*.'\")\n"
            "        else:\n"
            "            q, r = divmod(o, 15)\n"
            "            lit = f'{o:X}.' if o <= 15 else (f'F{q:X}*{r:X}+.' if q <= 15 and r else (f'F{q:X}*.' if q <= 15 else f'FF*{o-225:X}+.'))\n"
            "            parts.append(\"'O\" + lit + \"'\")\n"
            "    enc = ''.join(parts)\n"
            f"print({json.dumps(body)}.replace({json.dumps(tag)}, enc), end='')\n"
        )
    if k == 'vyx81006':
        return (
            f"d = '{D}'\n"
            "enc = d.replace('\\\\', '\\\\\\\\').replace('\"', '\\\\\"').replace('\\n', '\\\\n').replace('\\r', '\\\\r').replace('\\t', '\\\\t').replace('${', '\\\\${')\n"
            f"print({json.dumps(body)}.replace({json.dumps(tag)}, enc), end='')\n"
        )
    return (
        f"d = '{D}'\n"
        "enc = d.replace('\\\\', '\\\\\\\\').replace('\"', '\\\\\"').replace('\\n', '\\\\n').replace('\\r', '\\\\r').replace('\\t', '\\\\t')\n"
        f"print({json.dumps(body)}.replace({json.dumps(tag)}, enc), end='')\n"
    )


labels = {
    'cupscript81006': [
        'cupscript',
        'Python-hosted scripting language with lists (>), func/->, and if/for/while / QuickJS',
    ],
    'arianna81006': [
        'ariannamethod.ai',
        'AML field commands and Python-indented functions, text, lists, and maps / QuickJS',
    ],
    'vyx81006': [
        'vyx',
        'Self-hosted systems language with String::from, scalar/byte slicing, and ${} / QuickJS',
    ],
    'brocoli81006': [
        'brocoli',
        'Typed B-derived systems language with tagged unions, vectors, and syscalls / QuickJS',
    ],
    'norini81006': [
        'nori.ni',
        '2D directional stack-based esolang with hex literals and NOS-op-TOS math / QuickJS',
    ],
}

wrap = {
    'cupscript81006': emit_cupscript,
    'arianna81006': emit_arianna,
    'vyx81006': emit_vyx,
    'brocoli81006': emit_brocoli,
    'norini81006': emit_norini,
}

tests = {
    'cupscript81006': [
        (
            'print(tostr((1 + 2) * 3 - 4 / 2 + 5 % 3 ^ 2) + ":" + tostr(toint("15") + 3))',
            '12:18\n',
        ),
        (
            'a = [10, 20, 30, [40, 50]]\n'
            'func add_two(x, y) -> x + y + 2\n'
            'func pick(arr)\n'
            '    return arr>3>1\n'
            'end\n'
            'print(add_two(a>1, pick(a)))',
            '72\n',
        ),
        (
            'out = ""\n'
            'for i = 0 till 6 do\n'
            '    if i % 3 == 0 and i % 2 == 0 then\n'
            '        out = out + tostr(i) + "A"\n'
            '    else if i % 2 == 0 then\n'
            '        out = out + tostr(i) + "B"\n'
            '    else\n'
            '        out = out + tostr(i) + "C"\n'
            '    end\n'
            'end\n'
            'j = 0\n'
            'out = out + "|"\n'
            'while j != 3 do\n'
            '    out = out + tostr(j)\n'
            '    j = j + 1\n'
            'end\n'
            'print(out)',
            '0A1C2B3C4B5C|012\n',
        ),
    ],
    'arianna81006': [
        (
            'PROPHECY 7\n'
            'PAIN 0.3\n'
            'TENSION 0.4\n'
            'mood = PAIN + TENSION\n'
            'if mood > 0.5:\n'
            '    PRINT text_fixed(mood, 2)\n'
            'else:\n'
            '    PRINT "calm"\n',
            '0.70\n',
        ),
        (
            'def fact(n):\n'
            '    if n <= 1:\n'
            '        return 1\n'
            '    return n * fact(n - 1)\n'
            'PRINT text_concat("5!=", text_fixed(fact(5), 0))\n'
            'PRINT text_slice("abcdef", 1, 4)\n',
            '5!=120\nbcd\n',
        ),
        (
            'xs = list_new()\n'
            'list_push(xs, "a")\n'
            'list_push(xs, "bc")\n'
            'm = map_new()\n'
            'map_set(m, "k", 42)\n'
            'assert(map_get(m, "k") == 42, "bad")\n'
            'PRINT list_key(xs)\n',
            '2:1:a2:bc\n',
        ),
    ],
    'vyx81006': [
        (
            'module app;\n'
            'fn main() -> i32 {\n'
            '    let g = String::from("Vyx:lang");\n'
            '    let first = g[0];\n'
            '    let rest = g[4..];\n'
            '    print("${first}-${rest}\\n");\n'
            '    return 0;\n'
            '}\n',
            'V-lang\n',
        ),
        (
            'module math;\n'
            'fn fib(n: i32) -> i32 {\n'
            '    if n <= 1 { return n; }\n'
            '    return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'fn main() -> i32 {\n'
            '    let r = fib(7);\n'
            '    print("fib=${r}");\n'
            '    return 0;\n'
            '}\n',
            'fib=13',
        ),
        (
            'module loop;\n'
            'fn main() -> i32 {\n'
            '    let mut i = 1;\n'
            '    let mut acc = 0;\n'
            '    while i <= 5 {\n'
            '        acc = acc + i * i;\n'
            '        i = i + 1;\n'
            '    }\n'
            '    print("sumsq=${acc}");\n'
            '    return 0;\n'
            '}\n',
            'sumsq=55',
        ),
    ],
    'brocoli81006': [
        (
            'banner "OK:";\n'
            'main() {\n'
            '  auto i;\n'
            '  extrn banner;\n'
            '  write(1, banner, 3);\n'
            '  i = 0;\n'
            '  while (i < 4) {\n'
            '    putchar(65 + i);\n'
            '    i++;\n'
            '  }\n'
            '  print("\\n");\n'
            '}\n',
            'OK:ABCD\n',
        ),
        (
            'union value {\n'
            '  integer 0,\n'
            '  real 0.0f,\n'
            '  pair (0, 0)\n'
            '};\n'
            'main() {\n'
            '  union value v;\n'
            '  v.pair[0] = 6;\n'
            '  v.pair[1] = 7;\n'
            '  v.integer = v.pair[0] * v.pair[1];\n'
            '  if (v is value.integer) {\n'
            '    printf("int=%d", v.integer);\n'
            '  }\n'
            '}\n',
            'int=42',
        ),
        (
            'plural(count) {\n'
            '  if (count == 1) return("");\n'
            '  return("s");\n'
            '}\n'
            'main() {\n'
            '  extrn items;\n'
            '  printf("%s:%d%s", items[1], 3, plural(3));\n'
            '}\n'
            'items [2] "one", "item";\n',
            'item:3s',
        ),
    ],
    'norini81006': [
        (
            '>34+v\n'
            ';O*2<\n',
            '14',
        ),
        (
            '>3>:O1-:?v;\n'
            '  ^      <\n',
            '321',
        ),
        (
            '>123VOWOOF4*5+.5K;\n',
            '231A101',
        ),
    ],
}

bad = {
    'cupscript81006': [
        '',
        'print(1 / 0)',
        'print(missing_var)',
        'func f(x)\n  print(x)',
    ],
    'arianna81006': [
        '',
        'while 1 == 1:\n    x = 1\n',
        'PRINT unknown_fn(1)\n',
        'assert(0, "failed")\n',
    ],
    'vyx81006': [
        '',
        'module app; fn foo() -> i32 { return 1; }',
        'module app; fn main() -> i32 { let s = String::from("hi"); print(s[99]); return 0; }',
        'module app; fn main() -> i32 { let x = 1 / 0; return 0; }',
    ],
    'brocoli81006': [
        '',
        'main() { extrn strings; print(strings[10]); }\nstrings [3] "a", "b", "c";',
        'main() { auto x; x = 10; x = 3.14f; }',
        'main() { auto x; x = 1 / 0; }',
    ],
    'norini81006': [
        '',
        ">'unterminated",
        '>O;',
        '>10/;',
    ],
}

refs = {
    'cupscript81006': 'https://github.com/Fus3n/cupscript',
    'arianna81006': 'https://github.com/ariannamethod/ariannamethod.ai',
    'vyx81006': 'https://github.com/vyx-lang/vyx',
    'brocoli81006': 'https://github.com/jahan-addison/brocoli',
    'norini81006': 'https://github.com/aquaslvt/nori.ni',
}


def register(reg):
    for k in wrap:
        ts = tests[k]
        assert len(ts) >= 3 and all(len(set(s)) >= 2 for s in zip(*ts)), k
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp81006a_{k}.js'], ts, refs[k])
