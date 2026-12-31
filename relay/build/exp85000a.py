import json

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


def emit_cslash(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('C_Slash wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '[{"$print":"' + json.dumps(left)[1:-1] + D + json.dumps(right)[1:-1] + '"}]\n'
    return _make_source(raw, prog, 'cslash85000')


def emit_lelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'program W {\n'
        '    Write("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'lelang85000')


def emit_kirillpp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('KirillPlusPlus wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'show("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'kirillpp85000')


wrap = {
    'cslash85000': emit_cslash,
    'lelang85000': emit_lelang,
    'kirillpp85000': emit_kirillpp,
}


# --- Positive controls & negative checks ---

_CSLASH_CTRL_1 = """\
// Basic print, variables, and arithmetic from README
[
    { "$print": "Hello, World!" },
    { "$var": { "name": "x", "value": 5 } },
    { "$print": { "$mul": [{ "$get": "x" }, 2] } },
    { "$print": { "$add": [10, 20, { "$pow": [2, 3] }] } }
]
"""

_CSLASH_CTRL_2 = """\
/* Functions, recursion, and conditionals */
[
    {
        "$func": {
            "name": "fact",
            "params": ["n"],
            "body": [
                {
                    "$if": { "$lte": [{ "$get": "n" }, 1] },
                    "then": [{ "$return": 1 }],
                    "else": [
                        {
                            "$return": {
                                "$mul": [
                                    { "$get": "n" },
                                    { "$call": { "name": "fact", "args": [{ "$sub": [{ "$get": "n" }, 1] }] } }
                                ]
                            }
                        }
                    ]
                }
            ]
        }
    },
    { "$print": { "$call": { "name": "fact", "args": [6] } } }
]
"""

_CSLASH_CTRL_3 = """\
// Loops ($while, $for) and arrays ($array, $push, $pop, $index, $len)
[
    { "$var": { "name": "arr", "value": { "$array": [3, 6] } } },
    { "$push": { "array": "arr", "value": 9 } },
    { "$var": { "name": "sum", "value": 0 } },
    {
        "$for": {
            "var": "i",
            "from": 0,
            "to": { "$len": { "$get": "arr" } },
            "body": [
                { "$var": { "name": "sum", "value": { "$add": [{ "$get": "sum" }, { "$index": [{ "$get": "arr" }, { "$get": "i" }] }] } } }
            ]
        }
    },
    { "$var": { "name": "last", "value": { "$pop": "arr" } } },
    { "$print": { "$concat": ["sum=", { "$get": "sum" }, ",last=", { "$get": "last" }, ",rem=", { "$length": { "$get": "arr" } }] } }
]
"""

_CSLASH_CTRL_4 = """\
// Logic ($and, $or, $not), $while, and $try/$catch
[
    { "$var": { "name": "k", "value": 1 } },
    { "$var": { "name": "acc", "value": 1 } },
    {
        "$while": { "$and": [{ "$lte": [{ "$get": "k" }, 4] }, { "$not": { "$eq": [{ "$get": "k" }, 99] } }] },
        "body": [
            { "$var": { "name": "acc", "value": { "$mul": [{ "$get": "acc" }, { "$get": "k" }] } } },
            { "$var": { "name": "k", "value": { "$add": [{ "$get": "k" }, 1] } } }
        ]
    },
    {
        "$try": {
            "body": [{ "$print": { "$div": [1, 0] } }],
            "catch": [{ "$print": { "$concat": ["caught;acc=", { "$get": "acc" }] } }]
        }
    }
]
"""

_LELANG_CTRL_1 = """\
program myProgram
{
	# variable declarations and constants
	int a, b, c;
	bool cond;
	cte int d:=89, e:=77;
	decimal myDec;
	str name;

	a:=3+5+90*2;
	c:=5;
	cond:=false;
	myDec:=3.14f;

	if(c>2 && a>2)
		Write("if1:");
		if(cond)
			Write("if2:");
		else
			Write("else2:");
		endif
	else
		Write("else1:");
	endif

	while(c>2)
		Write("o");
		c := c - 1;
	next

	Write("|d=" + d + "|e=" + e + "|dec=" + myDec + "\n");
}
"""

_LELANG_CTRL_2 = """\
program loopSum
{
	int i := 1, sum := 0;
	while(i <= 10)
		if(i % 2 == 0)
			sum := sum + i * 2;
		else
			sum := sum + i;
		endif
		i := i + 1;
	next
	Write("sum=" + sum + "\n");
}
"""

_LELANG_CTRL_3 = """\
program logicTest
{
	bool p := true, q := false;
	str tag := "ok";
	if((p || q) && !(p && q))
		Write(tag + ":" + (42 / 5) + ":" + (42 % 5) + "\n");
	else
		Write("bad\n");
	endif
}
"""

_LELANG_CTRL_4 = """\
program nestedCond
{
	int x := 10, y := 20;
	if(x < y)
		if(y - x == 10)
			Write("exact");
		else
			Write("diff");
		endif
	endif
	Write("End\n");
}
"""

_KIRILLPP_CTRL_1 = """\
// Program to test If, Else if, and Else statements
STORE 1 IN b
if(1>1) STARTIF
    STORE 2 IN b
ENDIF
elif(1>2) STARTELIF
    STORE 3 IN b
ENDELIF
STARTELSE
    STORE 4 IN b
ENDELSE
show(b)
"""

_KIRILLPP_CTRL_2 = """\
// Arithmetic, comparison, and elif branch selection
STORE 15 IN x
STORE 3 IN y
STORE x / y + 7 IN z
if(z < 10) STARTIF
    STORE "small" IN tag
ENDIF
elif(z == 12) STARTELIF
    STORE "exact" IN tag
ENDELIF
STARTELSE
    STORE "large" IN tag
ENDELSE
show(tag + ":" + z)
"""

_KIRILLPP_CTRL_3 = """\
// Nested conditional blocks and logical operators
STORE 8 IN a
STORE 4 IN b
if(a > 5 and b < 10) STARTIF
    if(a % b == 0) STARTIF
        show("divisible")
    ENDIF
    STARTELSE
        show("indivisible")
    ENDELSE
ENDIF
STARTELSE
    show("out")
ENDELSE
"""

_KIRILLPP_CTRL_4 = """\
// Direct literal printing and boolean negation
STORE False IN flag
if(not flag) STARTIF
    show("active:" + (6 * 7 - 2))
ENDIF
"""


SPECS = {
    'cslash85000': (
        'C_Slash',
        'C/ (C-Slash) JSON-extended logic-driven language ($print/$var/$get/$add..$pow/$if/$while/$for/$func/$call/$try) / CPython WASI',
        'https://github.com/Desilly/C_Slash',
        [
            (_CSLASH_CTRL_1, 'Hello, World!\n10\n38\n'),
            (_CSLASH_CTRL_2, '720\n'),
            (_CSLASH_CTRL_3, 'sum=18,last=9,rem=2\n'),
            (_CSLASH_CTRL_4, 'caught;acc=24\n'),
        ],
        [
            '[{"$print": {"$get": "missing_var"}}]\n',
            '[{"$unknownOp": 1}]\n',
            '{"$print": "not_an_array"}\n',
        ],
    ),
    'lelang85000': (
        'LeLang',
        'Le statically-typed imperative language (program/int/bool/decimal/str/cte/:=/if-else-endif/while-next/Write/Read) / CPython WASI',
        'https://github.com/allantargino/LeLang',
        [
            (_LELANG_CTRL_1, 'if1:else2:ooo|d=89|e=77|dec=3.14\n'),
            (_LELANG_CTRL_2, 'sum=85\n'),
            (_LELANG_CTRL_3, 'ok:8:2\n'),
            (_LELANG_CTRL_4, 'exactEnd\n'),
        ],
        [
            'program Bad { cte int k := 10; k := 20; }\n',
            'program Bad { int x := "wrong"; Write(x); }\n',
            'program Bad { Write(undeclared); }\n',
        ],
    ),
    'kirillpp85000': (
        'KirillPlusPlus',
        'Kirill++ beginner imperative language (STORE..IN, if/STARTIF/ENDIF, elif/STARTELIF/ENDELIF, STARTELSE/ENDELSE, show) / CPython WASI',
        'https://github.com/KirillMcQ/KirillPlusPlus',
        [
            (_KIRILLPP_CTRL_1, '4\n'),
            (_KIRILLPP_CTRL_2, 'exact:12\n'),
            (_KIRILLPP_CTRL_3, 'divisible\n'),
            (_KIRILLPP_CTRL_4, 'active:40\n'),
        ],
        [
            'show(undefined_var)\n',
            'if(1 < 2) STARTIF\n    STORE 1 IN x\n',
            'STORE 10 x\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85000a.py', k], tests, ref)
