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


def emit_govinda(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('GOVINDA wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'govinda85007')


def emit_manco(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'function main()\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        'end\n'
    )
    return _make_source(raw, prog, 'manco85007')


def emit_schlafen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'schreiben "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\nschlafen;\n'
    return _make_source(raw, prog, 'schlafen85007')


wrap = {
    'govinda85007': emit_govinda,
    'manco85007': emit_manco,
    'schlafen85007': emit_schlafen,
}


# --- Positive controls ---

_GOVINDA_CTRL_1 = """\
CREATE a = 10
CREATE b = 20
CREATE result = a + b
PRINT "Hello, World!"
PRINT result
"""

_GOVINDA_CTRL_2 = """\
FUNCTION factorial(n)
    IF n <= 1
        RETURN 1
    END
    RETURN n * factorial(n - 1)
END

PRINT factorial(5)
"""

_GOVINDA_CTRL_3 = """\
CREATE count = 1
CREATE sum = 0
WHILE count <= 5
    IF count > 2 AND NOT (count == 4)
        CREATE sum = sum + count
    END
    CREATE count = count + 1
END
PRINT sum
"""

_GOVINDA_CTRL_4 = """\
CREATE numbers = [10, 20, 30, 40]
APPEND(numbers, 50)
SET(numbers, 1, 25)
DELETE(numbers, 0)
PRINT STRING(numbers[0]) + ":" + STRING(LENGTH(numbers)) + ":" + STRING(ABS(-7))
"""


_MANCO_CTRL_1 = """\
-- Sum with reference parameter
function sum(integer a, integer b, integer& ret)
    ret = a + b
end

function main()
    integer ret = 0
    sum(1, 3, ret)
    print("The sum of 1 + 3 is ")
    print(ret)
    print("\\n")
end
"""

_MANCO_CTRL_2 = """\
-- While loop and conditional printing
function pairs(integer n)
    integer idx = 2
    while idx < n
        if idx % 2 == 0
            print(idx)
            print(" ")
        end
        idx = idx + 1
    end
end

function main()
    pairs(12)
end
"""

_MANCO_CTRL_3 = """\
-- elif branching, logical operators, and string concatenation
function classify(integer x, string& label)
    if x < 0
        label = "neg"
    elif x == 0
        label = "zero"
    elif (x > 0) and (x < 10)
        label = "small"
    else
        label = "big"
    end
end

function main()
    string a = ""
    string b = ""
    classify(5, a)
    classify(42, b)
    string tag = "ok"
    if true or false
        print(tag + "=" + a + ":" + b)
    end
end
"""

_MANCO_CTRL_4 = """\
-- Fixed-size arrays and string indexing
function main()
    integer arr[4]
    arr[0] = 3
    arr[1] = 6
    arr[2] = 9
    arr[3] = arr[0] + arr[2]
    string word = "xabc"
    word[0] = "M"
    print(word)
    print(":")
    print(arr[3])
end
"""


_SCHLAFEN_CTRL_1 = """\
// Divisors of 12
ganzzahl num = 12;
ganzzahl i = 2;
ganzzahl mod;
schreiben "divisors of ";
schreiben num;
neuezeile;
solange i < num / 2 + 1:
    mod = num % i,
    wenn mod ist 0:
        schreiben i,
        schreiben " ",
    i = i + 1,
;
schlafen;
"""

_SCHLAFEN_CTRL_2 = """\
// Palindrome check
ganzzahl num = 12321;
ganzzahl rev = 0;
ganzzahl digit;
ganzzahl temp = num;
solange temp > 0:
    digit = temp % 10,
    rev = rev * 10 + digit,
    temp = temp / 10,
;
wenn rev ist num:
    schreiben "palindrome",
;
wenn rev ist nicht num:
    schreiben "not palindrome",
schlafen;
"""

_SCHLAFEN_CTRL_3 = """\
// First n elements of the Fibonacci sequence
ganzzahl n = 7;
ganzzahl num = 0;
ganzzahl num2 = 1;
ganzzahl next = 0;
ganzzahl i = 1;
solange i < n + 1:
    wenn i ist 1:
        schreiben num,
        schreiben " ",
        i = i + 1,
    wenn i ist 2:
        schreiben num2,
        schreiben " ",
        i = i + 1,
    next = num + num2,
    num = num2,
    num2 = next,
    schreiben next,
    schreiben " ",
    i = i + 1,
schlafen;
"""

_SCHLAFEN_CTRL_4 = """\
// Booleans, floats, strings, and early schlafen
flieskommazahl pi = 3.5;
zweiteilig ok = richtig;
schnur msg = "val=";
wenn ok ist nicht falsch:
    schreiben msg,
    schreiben pi * 2.0,
    neuezeile,
    schlafen,
;
schreiben "unreachable";
schlafen;
"""


SPECS = {
    'govinda85007': (
        'GOVINDA',
        'GOVINDA imperative language (CREATE/PRINT/INPUT/IF-ELSE-END/WHILE/REPEAT/FUNCTION/RETURN/arrays/builtins) / CPython WASI',
        'https://github.com/Govindachari289/GOVINDA',
        [
            (_GOVINDA_CTRL_1, 'Hello, World!\n30\n'),
            (_GOVINDA_CTRL_2, '120\n'),
            (_GOVINDA_CTRL_3, '8\n'),
            (_GOVINDA_CTRL_4, '25:4:7\n'),
        ],
        [
            'PRINT missing_var\n',
            'IF 1 == 1\nPRINT "unclosed"\n',
            'CREATE x = 10 / 0\n',
        ],
    ),
    'manco85007': (
        'MancoLanguage',
        'Manco statically-typed imperative language (integer/decimal/bool/string/arrays/ref params &/if-elif-else/while/print) / CPython WASI',
        'https://github.com/RodrigoPAml/MancoLanguage',
        [
            (_MANCO_CTRL_1, 'The sum of 1 + 3 is 4\n'),
            (_MANCO_CTRL_2, '2 4 6 8 10 '),
            (_MANCO_CTRL_3, 'ok=small:big'),
            (_MANCO_CTRL_4, 'Mabc:12'),
        ],
        [
            'function main()\n    integer x = "bad"\nend\n',
            'function helper()\n    print(1)\nend\n',
            'function main()\n    print(undeclared)\nend\n',
        ],
    ),
    'schlafen85007': (
        'schlafen',
        'Schlafen German-keyword esoteric language (ganzzahl/flieskommazahl/schnur/zweiteilig/wenn/solange/ist/schreiben/neuezeile/schlafen) / CPython WASI',
        'https://github.com/zslti/schlafen',
        [
            (_SCHLAFEN_CTRL_1, 'divisors of 12\n2 3 4 6 '),
            (_SCHLAFEN_CTRL_2, 'palindrome'),
            (_SCHLAFEN_CTRL_3, '0 1 1 2 3 5 8 '),
            (_SCHLAFEN_CTRL_4, 'val=7.0\n'),
        ],
        [
            'schreiben missing_var;\nschlafen;\n',
            'ganzzahl x = "wrong";\nschlafen;\n',
            'schreiben "unclosed\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85007a.py', k], tests, ref)
