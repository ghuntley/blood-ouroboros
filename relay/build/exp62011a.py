"""Module contract for exp620 lane 11:
POOL2, progsbase, OWBasic, LPS, Megalog, PARMACS.
"""
import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'pool262011': ['POOL2', 'Philips/CWI Parallel Object-Oriented Language: CLASS, BODY, ! send, ANSWER / CPython WASI'],
    'progsbase62011': ['progsbase', 'Timeless portable typed language: double d-literals, char[], References / CPython WASI'],
    'owbasic62011': ['OWBasic', 'Casio Pocket Viewer structured BASIC: STRUCT, FUNCTION, DIM/AS, PRINT / CPython WASI'],
    'lps62011': ['LPS', 'Logic Production Systems: fluents, actions, Event Calculus initiates/terminates / CPython WASI'],
    'megalog62011': ['Megalog', 'ECRC KBMS: persistent relational database (relation/insert/delete) + Prolog / CPython WASI'],
    'parmacs62011': ['PARMACS', 'Argonne parallel C macros: MAIN_ENV, LOCK, BARRIER, CREATE, WAIT_FOR_END / CPython WASI'],
}

refs = {
    'pool262011': 'en.wikipedia.org/wiki/POOL_(programming_language)',
    'progsbase62011': 'progsbase.com/docs',
    'owbasic62011': 'pldb.io/concepts/owbasic.html',
    'lps62011': 'logicalcontracts.com',
    'megalog62011': 'pldb.io/concepts/megalog.html',
    'parmacs62011': 'netlib.org/parmacs',
}

tests = {
    'pool262011': [
        (
            "CLASS Worker\n"
            "  VAR acc : int\n"
            "  METHOD add(x : int) : int\n"
            "  BEGIN\n"
            "    acc := acc + x;\n"
            "    RETURN acc\n"
            "  END add\n"
            "BODY\n"
            "  acc := 10;\n"
            "  ANSWER(add);\n"
            "  ANSWER(add)\n"
            "END Worker\n"
            "CLASS Root\n"
            "  VAR w : Worker; r : int\n"
            "BODY\n"
            "  w := NEW Worker;\n"
            "  r := w ! add(15);\n"
            "  r := w ! add(17);\n"
            "  WRITE(r)\n"
            "END Root\n",
            "42",
        ),
        (
            "CLASS Root\n"
            "  ROUTINE fact(n : int) : int\n"
            "  BEGIN\n"
            "    IF n <= 1 THEN RETURN 1 ELSE RETURN n * fact(n - 1) FI\n"
            "  END fact\n"
            "BODY\n"
            "  WRITE(fact(5)); WRITELN\n"
            "END Root\n",
            "120\n",
        ),
        (
            "CLASS Root\n"
            "  VAR c : int\n"
            "BODY\n"
            "  c := 65;\n"
            "  WHILE c <= 67 DO WRITECH(c); c := c + 1 OD\n"
            "END Root\n",
            "ABC",
        ),
    ],
    'progsbase62011': [
        (
            "function AddToRef(ref : NumberReference, x : double) : void\n"
            "begin\n"
            "  ref.numberValue = ref.numberValue + x;\n"
            "end\n"
            "function Main() : void\n"
            "var\n"
            "  r : NumberReference;\n"
            "begin\n"
            "  r = CreateNumberReference(10d);\n"
            "  AddToRef(r, 32d);\n"
            "  WriteNumber(r.numberValue);\n"
            "end\n",
            "42",
        ),
        (
            "function Main() : void\n"
            "var\n"
            "  s : char [];\n"
            "  i : double;\n"
            "begin\n"
            "  s = \"ACE\";\n"
            "  for i = 0d to s.Length - 1d step 1d do\n"
            "    WriteChar(65d + i * 2d);\n"
            "  end\n"
            "  WriteChar(10d);\n"
            "end\n",
            "ACE\n",
        ),
        (
            "function Fact(n : double) : double\n"
            "begin\n"
            "  if n <= 1d then\n"
            "    return 1d;\n"
            "  else\n"
            "    return n * Fact(n - 1d);\n"
            "  end\n"
            "end\n"
            "function Main() : void\n"
            "begin\n"
            "  WriteString(\"5!=\");\n"
            "  WriteNumber(Fact(5d));\n"
            "end\n",
            "5!=120",
        ),
    ],
    'owbasic62011': [
        (
            "STRUCT Pair\n"
            "  x AS INT\n"
            "  y AS INT\n"
            "ENDSTRUCT\n"
            "DIM p AS Pair\n"
            "p.x = 19\n"
            "p.y = 23\n"
            "PRINT p.x + p.y\n",
            "42\n",
        ),
        (
            "FUNCTION SumTo(n AS INT) AS INT\n"
            "  DIM i AS INT\n"
            "  DIM s AS INT\n"
            "  s = 0\n"
            "  FOR i = 1 TO n\n"
            "    s = s + i\n"
            "  NEXT i\n"
            "  RETURN s\n"
            "END FUNCTION\n"
            "PRINT SumTo(6);\n",
            "21",
        ),
        (
            "DIM k AS INT\n"
            "k = 65\n"
            "WHILE k <= 67\n"
            "  PRINT CHR$(k);\n"
            "  k = k + 1\n"
            "WEND\n",
            "ABC",
        ),
    ],
    'lps62011': [
        (
            "maxTime(3).\n"
            "fluent temp(T), heater_on.\n"
            "action heat_up.\n"
            "initially temp(15).\n"
            "heater_on initiates heater_on after heat_up.\n"
            "if temp(T), T < 18 then write(T), write(':'), heat_up.\n"
            "if heater_on then write('ON').\n",
            "15:15:ON15:ON",
        ),
        (
            "maxTime(2).\n"
            "fluent step(N).\n"
            "action inc.\n"
            "initially step(1).\n"
            "step(2) initiates step(2) after inc.\n"
            "step(1) terminates step(1) after inc.\n"
            "if step(1) then write('A'), inc.\n"
            "if step(2) then write('B'), nl.\n",
            "AB\n",
        ),
        (
            "maxTime(1).\n"
            "action go.\n"
            "fact(0, 1).\n"
            "fact(N, F) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n"
            "if fact(5, F) then write(F).\n",
            "120",
        ),
    ],
    'megalog62011': [
        (
            "relation emp(name, dept).\n"
            "emp(ada, comp).\n"
            "emp(alan, logic).\n"
            "?- insert(emp(grace, comp)), delete(emp(ada, comp)), emp(Who, comp), write(Who), nl.\n",
            "grace\n",
        ),
        (
            "relation score(k, v).\n"
            "score(a, 19).\n"
            "score(b, 23).\n"
            "total(S) :- score(a, X), score(b, Y), S is X + Y.\n"
            "?- total(S), write(S).\n",
            "42",
        ),
        (
            "append([], Ys, Ys).\n"
            "append([H|T], Ys, [H|Zs]) :- append(T, Ys, Zs).\n"
            "emit_all([]).\n"
            "emit_all([H|T]) :- put(H), emit_all(T).\n"
            "?- append([65, 66], [67], R), emit_all(R).\n",
            "ABC",
        ),
    ],
    'parmacs62011': [
        (
            "MAIN_ENV\n"
            "LOCKDEC(lk);\n"
            "int total = 0;\n"
            "void worker(int x) {\n"
            "  LOCK(lk);\n"
            "  total += x;\n"
            "  UNLOCK(lk);\n"
            "}\n"
            "int main() {\n"
            "  MAIN_INITENV;\n"
            "  LOCKINIT(lk);\n"
            "  CREATE(worker, 19);\n"
            "  CREATE(worker, 23);\n"
            "  WAIT_FOR_END(2);\n"
            "  printf(\"%d\", total);\n"
            "  MAIN_END;\n"
            "  return 0;\n"
            "}\n",
            "42",
        ),
        (
            "MAIN_ENV\n"
            "int main() {\n"
            "  MAIN_INITENV;\n"
            "  for (int i = 65; i <= 67; i++) {\n"
            "    putchar(i);\n"
            "  }\n"
            "  putchar(10);\n"
            "  MAIN_END;\n"
            "  return 0;\n"
            "}\n",
            "ABC\n",
        ),
        (
            "MAIN_ENV\n"
            "int fact(int n) {\n"
            "  if (n <= 1) return 1;\n"
            "  return n * fact(n - 1);\n"
            "}\n"
            "int main() {\n"
            "  MAIN_INITENV;\n"
            "  printf(\"5!=%d\", fact(5));\n"
            "  MAIN_END;\n"
            "  return 0;\n"
            "}\n",
            "5!=120",
        ),
    ],
}

bad = {
    'pool262011': [
        'CLASS Worker BODY ANSWER(foo) END Worker CLASS Root VAR w : Worker BODY w := NEW Worker END Root',
        'CLASS Root BODY WRITE(missing) END Root',
    ],
    'progsbase62011': [
        'function Main() : void begin WriteNumber(1d / 0d); end',
        'function Main() : void begin x = 1d; end',
    ],
    'owbasic62011': [
        'PRINT 1 / 0',
        'IF 1 = 1 THEN\nPRINT "missing endif"\n',
    ],
    'lps62011': [
        'maxTime(1).\n',
        'if X is Y + 1 then write(1).',
    ],
    'megalog62011': [
        '?- 1 = 2.',
        'relation r(a).\n?- insert(other(1)).',
    ],
    'parmacs62011': [
        'int main() { return 0; }',
        'MAIN_ENV\nint main() { MAIN_INITENV; CREATE(missing, 1); MAIN_END; return 0; }',
    ],
}


def _dq_pieces(text: str, str_fn, ch_fn):
    out = []
    for part in re.findall(r'[\x20\x21\x23-\x7e]+|[^\x20\x21\x23-\x7e]', text):
        if 32 <= ord(part[0]) <= 126 and part[0] != '"':
            out.append(str_fn(part))
        else:
            out.append(ch_fn(ord(part)))
    return out


def _wrap_pool2(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.extend(_dq_pieces(a, lambda s: f'WRITE("{s}")', lambda c: f'WRITECH({c})'))
    parts.append(f'WRITE("{D}")')
    if b:
        parts.extend(_dq_pieces(b, lambda s: f'WRITE("{s}")', lambda c: f'WRITECH({c})'))
    res = Source(f"CLASS Root\nBODY\n  {'; '.join(parts)}\nEND Root\n")
    res.raw = raw
    return res


def _wrap_progsbase(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    esc = {'\n': '\\n', '\t': '\\t', '\r': '\\r', '\\': '\\\\', '"': '\\"'}
    def enc(s):
        out = []
        for part in re.findall(r'[\x20-\x7e\n\t\r]+|[^\x20-\x7e\n\t\r]', s):
            if part[0] in '\n\t\r' or 32 <= ord(part[0]) <= 126:
                body = ''.join(esc.get(ch, ch) for ch in part)
                out.append(f'WriteString("{body}");')
            else:
                out.append(f'WriteChar({ord(part)}d);')
        return out
    parts = []
    if a:
        parts.extend(enc(a))
    parts.append(f'WriteString("{D}");')
    if b:
        parts.extend(enc(b))
    res = Source(f"function Main() : void\nbegin\n  {' '.join(parts)}\nend\n")
    res.raw = raw
    return res


def _wrap_owbasic(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    def enc(s):
        out = []
        for part in re.findall(r'[\x20-\x7e]+|[^\x20-\x7e]', s):
            if 32 <= ord(part[0]) <= 126:
                out.append(f'"{part.replace(chr(34), chr(34)*2)}"')
            else:
                out.append(f'CHR$({ord(part)})')
        return out
    items = []
    if a:
        items.extend(enc(a))
    items.append(f'"{D}"')
    if b:
        items.extend(enc(b))
    res = Source(f"PRINT {'; '.join(items)};\n")
    res.raw = raw
    return res


def _wrap_lps_or_megalog(raw: str, prefix: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    esc = {'\n': '\\n', '\t': '\\t', '\r': '\\r', '\\': '\\\\', "'": "\\'"}
    def enc(s):
        out = []
        for part in re.findall(r'[\x20-\x7e\n\t\r]+|[^\x20-\x7e\n\t\r]', s):
            if part[0] in '\n\t\r' or 32 <= ord(part[0]) <= 126:
                body = ''.join(esc.get(ch, ch) for ch in part)
                out.append(f"write('{body}')")
            else:
                out.append(f"put({ord(part)})")
        return out
    goals = []
    if a:
        goals.extend(enc(a))
    goals.append(f"write('{D}')")
    if b:
        goals.extend(enc(b))
    res = Source(f"{prefix}{', '.join(goals)}.\n")
    res.raw = raw
    return res


def _wrap_parmacs(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    esc = {'\n': '\\n', '\t': '\\t', '\r': '\\r', '\\': '\\\\', '"': '\\"'}
    def enc(s):
        out = []
        for part in re.findall(r'[\x20-\x7e\n\t\r]+|[^\x20-\x7e\n\t\r]', s):
            if part[0] in '\n\t\r' or 32 <= ord(part[0]) <= 126:
                body = ''.join(esc.get(ch, ch) for ch in part)
                out.append(f'fputs("{body}", stdout);')
            else:
                out.append(f'putchar({ord(part)});')
        return out
    parts = []
    if a:
        parts.extend(enc(a))
    parts.append(f'fputs("{D}", stdout);')
    if b:
        parts.extend(enc(b))
    res = Source(f"MAIN_ENV\nint main() {{\n  MAIN_INITENV;\n  {' '.join(parts)}\n  MAIN_END;\n  return 0;\n}}\n")
    res.raw = raw
    return res


wrap = {
    'pool262011': _wrap_pool2,
    'progsbase62011': _wrap_progsbase,
    'owbasic62011': _wrap_owbasic,
    'lps62011': lambda r: _wrap_lps_or_megalog(r, 'maxTime(1).\nif true then '),
    'megalog62011': lambda r: _wrap_lps_or_megalog(r, '?- '),
    'parmacs62011': _wrap_parmacs,
}


def dyn(d: str, k: str = '') -> str:
    return d


def js_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP62011@@'
    while tag in t:
        tag += '@'
    return f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join('{D}'));\n"


def py_wrap(t: str) -> str:
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = '@@EXP62011@@'
    while tag in t:
        tag += '@'
    return f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, '{D}'), end='')\n"


def register(reg):
    for k in labels:
        reg(k, 'python', ['-B', '/tools/exp62011a.py', k], tests[k], refs[k])
