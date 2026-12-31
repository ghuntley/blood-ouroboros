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


def emit_funcraft(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('FunctionCraft wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'def main()\n    puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\nend\n'
    return _make_source(raw, prog, 'funcraft90042')


def emit_panspark(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('PanSpark wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'PRINT "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\nHALT\n'
    return _make_source(raw, prog, 'panspark90042')


def emit_grift(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(display "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'grift90042')


wrap = {
    'funcraft90042': emit_funcraft,
    'panspark90042': emit_panspark,
    'grift90042': emit_grift,
}


_FUNCRAFT_CTRL_1 = """\
def sum(a, b)
    return a + b;
end

pattern fib(n)
    | (n == 0) = 1
    | (n == 1) = 1
    | (n >= 2) = fib(n - 1) + fib(n - 2)
    # This is a comment
;

def main()
    =begin
    Block comment
    =end
    a = 5;
    b = 6;
    c = sum(a, b);
    d = fib.match(5);
    puts(c + d);
end
"""

_FUNCRAFT_CTRL_2 = """\
def insertionsort(arr, length)
    i = 1;
    loop do
        if (i >= length)
            break;
        end
        j = i;
        loop do
            if (j <= 0)
                break;
            end
            if (arr[j] < arr[j - 1])
                temp = arr[j];
                arr[j] = arr[j - 1];
                arr[j - 1] = temp;
            else
                break;
            end
            j = j - 1;
        end
        i = i + 1;
    end
end

def main()
    list = [5, 3, 8, 6, 2];
    puts("Sorted:");
    insertionsort(list, 5);
    for x in list
        puts(x);
    end
end
"""

_FUNCRAFT_CTRL_3 = """\
def apply_with_default(x, [y = 2])
    if (x > 0)
        return x + y;
    else
        return x - y;
    end
end

def main()
    f_ptr = method(:apply_with_default);
    add_fn = -> (a, b) { return a + b; };
    puts(f_ptr(5));
    puts(add_fn(10, f_ptr(4, 3)));
    for i in 1..3
        if (i == 2)
            next;
        end
        puts(i);
    end
end
"""

_FUNCRAFT_CTRL_4 = """\
def main()
    s = "H\\nell\\no";
    chomp(s);
    puts(s);
    puts(chop(chop(chop("painter"))));
    arr = [10, 20];
    push(arr, 30);
    puts(len(arr));
    puts(arr << 40);
end
"""


_PANSPARK_CTRL_1 = """\
$counter = auto
$result  = auto

POINT main
  SET 10 >> $counter
  SET 0  >> $result

POINT loop
  ADD $result $counter >> $result
  DEC $counter
  IF $counter > 0 >> loop

  PRINT $result
  HALT
"""

_PANSPARK_CTRL_2 = """\
POINT main
  SET 5 >> r0
  SET 1 >> r1
  CALL factorial
  PRINT r1
  HALT

POINT factorial
  IF r0 == 0 >> done
  MUL r1 r0 >> r1
  DEC r0
  CALL factorial

POINT done
  RET
"""

_PANSPARK_CTRL_3 = """\
$a = r0; $b = auto
SET 17 >> $a; SET -5 >> $b // inline comment
DIV $a $b >> r2
MOD $a $b >> r3
ABS r3 >> r4
SQRT 81 >> r5
POW 2 5 >> r6
PRINT r2
PRINT r3
PRINT r4
PRINT r5
PRINT r6
HALT
"""

_PANSPARK_CTRL_4 = """\
$tag = r0
SET "a;b" >> $tag
IF $tag == "a;b" >> ok ELSE bad

POINT ok
  AND 12 10 >> r1
  OR 4 1 >> r2
  XOR 15 9 >> r3
  SHL 3 4 >> r4
  PRINT $tag
  PRINT r1
  PRINT r2
  PRINT r3
  PRINT r4
  HALT

POINT bad
  PRINT "fail"
  HALT
"""


_GRIFT_CTRL_1 = """\
(define! quote! (vau! (x) #ignore x))
(define! square (lambda! (x) (multiply x x)))
(define! res1 (map square (list 1 2 3)))
(define! res2
  (let! ((x 2) ((y z) (list 3 x)))
    (add x (multiply y z))))
(display (value-to-string res1) "\\n"
         (integer-to-string res2) "\\n"
         (integer-to-string (divide -7 2)) "\\n"
         (integer-to-string (remainder -7 2)) "\\n")
"""

_GRIFT_CTRL_2 = """\
(define! quote! (vau! (x) #ignore x))
(define! here (current-context))
(define! n 0)
((lambda! () (bind here (quote! n) 12)))
(define! n-after n)
(unbind here (quote! n))
(define! has-n (binds? here (quote! n)))
(define! kind-err
  (catch! (first 1) e (evaluate-in! kind e)))
(define! caught
  (catch-kind! (first 1) type-error e 99))
(define! sorted (sort (list 3 1 2) less-than?))
(display (integer-to-string n-after) "\\n"
         (value-to-string has-n) "\\n"
         (value-to-string kind-err) "\\n"
         (integer-to-string caught) "\\n"
         (value-to-string sorted) "\\n"
         (bytes-to-string #bytes(104 105)) "\\n")
"""

_GRIFT_CTRL_3 = """\
(define! quote! (vau! (x) #ignore x))
(define! here (current-context))
(define! log "")
(finally!
  (catch! (raise (error (quote! boom) 42))
    e
    (bind here (quote! log) (join "caught:" (value-to-string (evaluate-in! kind e)))))
  (display log "+clean\\n"))
(display
  (conditional! ((less-than? 1 0) "no") (#true "yes")) "\\n"
  (value-to-string (equal? 0.0 -0.0)) "\\n"
  (value-to-string (same? 0.0 -0.0)) "\\n")
"""

_GRIFT_CTRL_4 = """\
(define! fact
  (lambda! (n)
    (if! (less-than? n 2)
      1
      (multiply n (fact (subtract n 1))))))
(define! parsed (read-form " (add 1 2) x" 0))
(display (integer-to-string (fact 6)) "\\n"
         (value-to-string parsed) "\\n"
         (integer-to-string (element-at (list 10 20 30) 2)) "\\n")
"""


SPECS = {
    'funcraft90042': (
        'Programming-Languages-And-Compiler-Course-Projects',
        'FunctionCraft functional-imperative language (def/end, pattern/match, -> lambdas, method(:f), if/else, for..in, loop do/break/next, puts/push/len/chop/chomp) / CPython WASI',
        'https://github.com/SoheilHajianManesh/Programming-Languages-And-Compiler-Course-Projects',
        [
            (_FUNCRAFT_CTRL_1, '19\n'),
            (_FUNCRAFT_CTRL_2, 'Sorted:\n2\n3\n5\n6\n8\n'),
            (_FUNCRAFT_CTRL_3, '7\n17\n1\n3\n'),
            (_FUNCRAFT_CTRL_4, 'Hello\npain\n3\n[10, 20, 30, 40]\n'),
        ],
        [
            'def main()\n    puts(missing_var);\nend\n',
            'def main()\n    a = 10;\n    for i in a\n        puts(i);\n    end\nend\n',
            'def main()\n    b = [1, 2];\n    b["bad"] = 5;\nend\n',
        ],
    ),
    'panspark90042': (
        'PanSpark',
        'PanSpark register-based VM scripting language ($var = auto/rN, ; packing, // comments, SET/PRINT/HALT, integer arithmetic & bitwise ops, POINT/JUMP/IF/JEQ..JLE/CALL/RET) / CPython WASI',
        'https://github.com/Verpitek/PanSpark',
        [
            (_PANSPARK_CTRL_1, '55\n'),
            (_PANSPARK_CTRL_2, '120\n'),
            (_PANSPARK_CTRL_3, '-3\n2\n2\n9\n32\n'),
            (_PANSPARK_CTRL_4, 'a;b\n8\n5\n6\n48\n'),
        ],
        [
            'SET 1 >> $undeclared\nHALT\n',
            'SET "hello" >> r0\nADD r0 1 >> r1\nHALT\n',
            'JUMP missing_label\nHALT\n',
        ],
    ),
    'grift90042': (
        'grift',
        'grift Kernel-style fexpr Lisp (vau!, lambda!, define!, let!, if!/when!/conditional!, contexts, evaluate/evaluate-in!, finally!/catch!/raise, display, #bytes) / CPython WASI',
        'https://github.com/gold-silver-copper/grift',
        [
            (_GRIFT_CTRL_1, '(1 4 9)\n8\n-3\n-1\n'),
            (_GRIFT_CTRL_2, '12\n#false\ntype-error\n99\n(1 2 3)\nhi\n'),
            (_GRIFT_CTRL_3, 'caught:boom+clean\nyes\n#true\n#false\n'),
            (_GRIFT_CTRL_4, '720\n((add 1 2) 1 10)\n30\n'),
        ],
        [
            '(add 1 1.5)\n',
            '(first 1)\n',
            '(bytes-to-string #bytes(255 254))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90042a.py', k], tests, ref)
