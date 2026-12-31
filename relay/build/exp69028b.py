from __future__ import annotations

D = '__INSERT_TABLE__'


class Source(str):
    pass


_ESC = str.maketrans({'\\': '\\\\', '"': '\\"', '\n': '\\n', '\r': '\\r', '\t': '\\t'})


def _chunk(s: str, n: int = 65536):
    if not s:
        return []
    return [s[i:i + n] for i in range(0, len(s), n)]


def _make_source(raw: str, text: str, k: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_ttcn(raw: str) -> Source:
    left, right = raw.split(D)
    parts = [f'    write("{c.translate(_ESC)}");' for c in _chunk(left)]
    parts.append(f'    write("{D}");')
    parts.extend(f'    write("{c.translate(_ESC)}");' for c in _chunk(right))
    return _make_source(raw, 'module TableEmit {\n  control {\n' + '\n'.join(parts) + '\n  }\n}\n', 'ttcn69028')


wrap = {
    'ttcn69028': emit_ttcn,
}

labels = {
    'ttcn69028': [
        'TTCN',
        'ETSI ES 201 873 / ITU-T Z.161 TTCN-3 testing language with modules, ports, templates, alt receive, verdicts, and control blocks / QuickJS WASI',
    ],
}


def _wrap_common(t: str):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s: str) -> str:
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t: str) -> str:
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    return f"std.out.puts({expr});\n"


def py_wrap(t: str) -> str:
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    return f"print(({expr}), end='')\n"


bad = {
    'ttcn69028': [
        'module Bad { control { var integer x := (; } }',
        'module Bad2 { control { log(missing_sym); } }',
    ],
}

_TTCN_ALT = """\
module TestSystem {
  type integer myNewType (0..50);
  type record Request {
    myNewType param1,
    charstring param2
  }
  type port cEnv_type message {
    out Request;
    in Request;
  }
  type component sSystem {
    port cEnv_type cEnv;
  }
  template Request Good_Req := { param1 := 42, param2 := "ok" };
  template Request Alt_Req := { param1 := 7, param2 := "no" };

  testcase tc_match() runs on sSystem {
    cEnv.send(Good_Req);
    alt {
      [] cEnv.receive(Alt_Req) { setverdict(fail); }
      [] cEnv.receive(Good_Req) { setverdict(pass); }
      [] cEnv.receive { setverdict(inconc); }
    }
  }

  control {
    var verdicttype v1;
    v1 := execute(tc_match());
    log("verdict=", v1);
  }
}
"""

_TTCN_FUNC = """\
module MathSuite {
  function fact(integer n) return integer {
    if (n <= 1) { return 1; }
    return n * fact(n - 1);
  }

  control {
    var integer sum := 0;
    for (var integer i := 1; i <= 5; i := i + 1) {
      sum := sum + fact(i);
    }
    log("sum=", sum);
  }
}
"""

_TTCN_RECORD = """\
module RecSuite {
  type record Pair { integer a, integer b }
  type component C { var integer acc := 0; }
  testcase tc_add(integer k) runs on C {
    var Pair p := { a := 11, b := k };
    acc := p.a + p.b;
    if (acc == 30) { setverdict(pass); } else { setverdict(fail); }
  }
  control {
    var verdicttype res := execute(tc_add(19));
    log("res=", res);
  }
}
"""


def register(reg) -> None:
    sample_raw = 'a"b\\c\nd\t__INSERT_TABLE__'
    sample_out = 'a"b\\c\nd\tZ'

    reg(
        'ttcn69028',
        'qjs',
        ['--std', '--script', '/tools/exp69028b_ttcn69028.js'],
        [
            (_TTCN_ALT, 'verdict= pass\n'),
            (_TTCN_FUNC, 'sum= 153\n'),
            (_TTCN_RECORD, 'res= pass\n'),
            (emit_ttcn(sample_raw).replace(D, 'Z'), sample_out),
        ],
        'https://en.wikipedia.org/wiki/TTCN-3',
    )
