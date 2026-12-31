D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_listen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = ';"' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'listen83026')


def emit_epizeuxis(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'epizeuxis83026')


def emit_webbase3(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '?? "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'webbaseiii83026')


wrap = {
    'listen83026': emit_listen,
    'epizeuxis83026': emit_epizeuxis,
    'webbaseiii83026': emit_webbase3,
}


# --- Positive controls & negative checks ---

_LISTEN_CTRL_1 = """\
// Infix arithmetic precedence and string append
;2-3+4*5a" apples"
"""

_LISTEN_CTRL_2 = """\
// Context chain: map *2, filter >4, end context, join with comma
;(1'2'3'4'5)M*2F>4;_s","a"\\n"
"""

_LISTEN_CTRL_3 = """\
// Branching in context (f) then join with colon
;(-1'13'-9)Mv>0f"above""below";_s":"a"\\n"
"""

_LISTEN_CTRL_4 = """\
// List distinct (d), reverse (r), and window/chunk (C)
;(5'2'5'3'1)dr s"-"a"\\n"
"""

_EPIZEUXIS_CTRL_1 = """\
; Recursive function and vector burst splice
(fn fact n (if (<= n 1) 1 (* n (fact (- n 1)))))
(println (fact 5) " " (+ (.. [10 20 30])))
"""

_EPIZEUXIS_CTRL_2 = """\
(let [xs (filter odd? (range 10))
      ys (map #(* % %) xs)]
  (println (x->js ys) " len=" (len ys)))
"""

_EPIZEUXIS_CTRL_3 = """\
(def cfg {:name "Epizeuxis" :nums [4 8 15]})
(println (:name cfg) ":" ((comp inc double) 10) ":" (loop 3 5 +))
"""

_EPIZEUXIS_CTRL_4 = """\
(println (reduce + 0 (map + [1 2 3] [10 20 30]))
         ":" (sect 1 3 "hello")
         ":" ((juxt halve triple) 6))
"""

_WEBBASE_CTRL_1 = """\
* Table creation, indexing, SEEK, and LIST
USE DATABASE mydb
CREATE TABLE customers (name CHAR(40), country CHAR(10))
USE customers
APPEND RECORD
REPLACE name WITH "Zeta Ltd", country WITH "NL"
APPEND RECORD
REPLACE name WITH "Acme Corp", country WITH "BE"
INDEX ON name TO BYNAME
SEEK "Acme Corp"
? FOUND(), TRIM(name), country
LIST
"""

_WEBBASE_CTRL_2 = """\
* Loop navigation and SUM / AVERAGE aggregates
CREATE TABLE deals (stage CHAR(12) LOOKUP ("Lead","Won","Lost"), amount NUM(8,2))
USE deals
APPEND RECORD
REPLACE stage WITH "Won", amount WITH 120.50
APPEND RECORD
REPLACE stage WITH "Lost", amount WITH 40.00
APPEND RECORD
REPLACE stage WITH "Won", amount WITH 79.50
SUM amount FOR stage == "Won" TO won_tot
AVERAGE amount TO avg_amt
STORE 0 TO cnt
GO TOP
DO WHILE .NOT. EOF()
  STORE cnt + 1 TO cnt
  SKIP 1
ENDDO
? won_tot, avg_amt, cnt
"""

_WEBBASE_CTRL_3 = """\
* DO CASE, IF/ELSE, and built-in date/string/math functions
STORE 85 TO score
DO CASE
  CASE score >= 90
    STORE "A" TO grade
  CASE score >= 80
    STORE "B" TO grade
  OTHERWISE
    STORE "C" TO grade
ENDCASE
IF UPPER(grade) == "B" .AND. .NOT. (score < 80)
  ? grade, SUBSTR("WebBaseIII", 4, 4), ROUND(3.14159, 2), WEEK("2026-01-08"), DATEADD("2026-01-08", 7)
ENDIF
"""

_WEBBASE_CTRL_4 = """\
* Multi-work-area relations and JOIN
CREATE TABLE sched (schedid CHAR(4), descr CHAR(20))
USE sched
APPEND RECORD
REPLACE schedid WITH "S1", descr WITH "FullTime"
INDEX ON schedid TO BYID
SELECT A
USE sched ALIAS A
SET INDEX TO BYID
SELECT B
CREATE TABLE emp (empid CHAR(4), schedid CHAR(4) LOOKUP sched.schedid DISPLAY descr)
USE emp ALIAS B
APPEND RECORD
REPLACE empid WITH "E1", schedid WITH "S1"
SET RELATION TO schedid INTO A
? B.empid, A.descr
JOIN WITH A TO joined FOR B.schedid == A.schedid
USE joined
? RECCOUNT(), descr
"""

SPECS = {
    'listen83026': (
        'Listen',
        'L=tn stack-based list-manipulation esolang (M/F/P/S/N/A/E/G/Z/W/C context ops, infix ops, list/string ops, static stack/map) / CPython WASI',
        'https://github.com/Ghilt/Listen',
        [
            (_LISTEN_CTRL_1, '19 apples'),
            (_LISTEN_CTRL_2, '6,8,10\n'),
            (_LISTEN_CTRL_3, 'below:above:below\n'),
            (_LISTEN_CTRL_4, '1-3-2-5\n'),
        ],
        [
            ';v+1\n',
            ';(1\'2)M*2"extra"\n',
            ';"unterminated\n',
        ],
    ),
    'epizeuxis83026': (
        'Epizeuxis',
        'Epizeuxis ClojureScript-inspired S-expression Lisp (fn/let/def/if/when/recur/vectors/dicts/sets/keywords/lambdas #(...)/higher-order ops) / CPython WASI',
        'https://github.com/phunanon/Epizeuxis',
        [
            (_EPIZEUXIS_CTRL_1, '120 60\n'),
            (_EPIZEUXIS_CTRL_2, '[1,9,25,49,81] len=5\n'),
            (_EPIZEUXIS_CTRL_3, 'Epizeuxis:22:8\n'),
            (_EPIZEUXIS_CTRL_4, '66:ell:[3 18]\n'),
        ],
        [
            '(do (fn bad x x) (println (bad 1)))\n',
            '(println (nonexistent 1 2))\n',
            '(println {a 1 b})\n',
        ],
    ),
    'webbaseiii83026': (
        'WebBaseIII',
        'WebBase-III (W3Script) dBASE III dialect (tables/work areas/relations/indexes/SEEK/IF/DO WHILE/DO CASE/SUM/AVERAGE/built-ins/?/??) / CPython WASI',
        'https://github.com/DDecoene/WebBaseIII',
        [
            (_WEBBASE_CTRL_1, '.T. Acme Corp BE\n1: Acme Corp | BE\n2: Zeta Ltd | NL\n'),
            (_WEBBASE_CTRL_2, '200 80 3\n'),
            (_WEBBASE_CTRL_3, 'B Base 3.14 2 2026-01-15\n'),
            (_WEBBASE_CTRL_4, 'E1 FullTime\n1 FullTime\n'),
        ],
        [
            'CREATE TABLE T (ID INT, BADCOL)\n',
            'CREATE TABLE T (AT TIME(15))\nUSE T\nAPPEND RECORD\nREPLACE AT WITH "08:07"\n',
            'CREATE TABLE T (ST CHAR(5) LOOKUP ("A","B"))\nUSE T\nAPPEND RECORD\nREPLACE ST WITH "C"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83026a.py', k], tests, ref)
