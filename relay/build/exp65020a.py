import json

D = '__INSERT_TABLE__'

class Source(str):
    pass

def _escape_cstr(s):
    out = []
    for ch in s:
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif ord(ch) < 32 or ord(ch) == 127:
            out.append('\\x%02x' % ord(ch))
        else:
            out.append(ch)
    return ''.join(out)

def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ once'

def _emit_forsp(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    res = Source('"' + _escape_cstr(left) + D + _escape_cstr(right) + '" puts')
    res.raw = raw
    res.k = 'forsp65020'
    return res

def _emit_latino(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    res = Source('poner("' + _escape_cstr(left) + D + _escape_cstr(right) + '")')
    res.raw = raw
    res.k = 'latino65020'
    return res

def _emit_oxml(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    esc_l = left.replace(']]>', ']]]]><![CDATA[>')
    esc_r = right.replace(']]>', ']]]]><![CDATA[>')
    res = Source('<o:program xmlns:o="http://www.o-xml.org/o"><![CDATA[' + esc_l + D + esc_r + ']]></o:program>')
    res.raw = raw
    res.k = 'oxml65020'
    return res

def _emit_harlan(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    res = Source('(print "' + _escape_cstr(left) + D + _escape_cstr(right) + '")')
    res.raw = raw
    res.k = 'harlan65020'
    return res

def _emit_ncl(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    res = Source('begin\n  asciiwrite("-", "' + _escape_cstr(left) + D + _escape_cstr(right) + '")\nend')
    res.raw = raw
    res.k = 'ncl65020'
    return res

def _emit_pict(raw):
    _check_raw(raw)
    left, right = raw.split(D)
    res = Source('pr !"' + _escape_cstr(left) + D + _escape_cstr(right) + '"')
    res.raw = raw
    res.k = 'pict65020'
    return res

wrap = {
    'forsp65020': _emit_forsp,
    'latino65020': _emit_latino,
    'oxml65020': _emit_oxml,
    'harlan65020': _emit_harlan,
    'ncl65020': _emit_ncl,
    'pict65020': _emit_pict,
}

def _pick_tag(s):
    idx = 0
    while True:
        tag = f'@@TBL{idx}@@'
        if tag not in s:
            return tag
        idx += 1

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    tag = _pick_tag(t)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts(({json.dumps(left)}+{json.dumps(tag)}+{json.dumps(right)}).split({json.dumps(tag)}).join(d));"
    )

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    tag = _pick_tag(t)
    return (
        f"d={D!r}\n"
        f"print(({left!r}+{tag!r}+{right!r}).replace({tag!r},d),end='')\n"
    )

labels = {
    'forsp65020': ['Forsp', 'Forth+Lisp CBPV stack and environment lambda calculus / QuickJS WASI'],
    'latino65020': ['latino', 'Spanish-keyword dynamic imperative and functional language / QuickJS WASI'],
    'oxml65020': ['o:XML', 'XML-syntax object-oriented and XPath/o:Path language / QuickJS WASI'],
    'harlan65020': ['harlan', 'Data-parallel GPU Lisp with kernel, iota and reduce / CPython WASI'],
    'ncl65020': ['NCAR Command Language', 'NCAR scientific array, attribute and span language / CPython WASI'],
    'pict65020': ['Pict', 'Pierce & Turner concurrent pi-calculus channel language / CPython WASI'],
}

_SPECS = {
    'forsp65020': (
        'qjs',
        ['--std', '--script', '/tools/exp65020a_forsp65020.js'],
        'github.com/xorvoid/forsp',
        [
            (
                '(\n'
                '  ($g (^g Y)) $rec\n'
                '  ($self $n (^n 1 - self ^n *) 1 0 ^n eq if) rec $factorial\n'
                '  5 factorial print\n'
                ')',
                '120\n',
            ),
            (
                '(("no" puts) ("yes" puts) \'t cswap $d force)',
                'yes',
            ),
            (
                "'a 'b cons car print",
                'a\n',
            ),
        ],
    ),
    'latino65020': (
        'qjs',
        ['--std', '--script', '/tools/exp65020a_latino65020.js'],
        'github.com/primitivorm/latino',
        [
            (
                'funcion fib(n)\n'
                '  si n <= 1\n'
                '    retorno n\n'
                '  fin\n'
                '  retorno fib(n - 1) + fib(n - 2)\n'
                'fin\n'
                'escribir("F=" .. fib(8))',
                'F=21\n',
            ),
            (
                'xs = [10, 20, 30]\n'
                's = 0\n'
                'desde (i = 0; i < longitud(xs); i++)\n'
                '  s += xs[i]\n'
                'fin\n'
                'poner(s)',
                '60',
            ),
            (
                'k = 3\n'
                'mientras k > 0\n'
                '  poner(k)\n'
                '  k = k - 1\n'
                'fin',
                '321',
            ),
        ],
    ),
    'oxml65020': (
        'qjs',
        ['--std', '--script', '/tools/exp65020a_oxml65020.js'],
        'en.wikipedia.org/wiki/O:XML',
        [
            (
                '<?xml version="1.0"?>\n'
                '<o:program xmlns:o="http://www.o-xml.org/o">\n'
                '  <o:type name="StringManipulator">\n'
                '    <o:function name="removeSpaces">\n'
                '      <o:param name="input"/>\n'
                '      <o:do>\n'
                '        <o:set result="\'\'"/>\n'
                '        <o:while test="contains($input, \' \')">\n'
                '          <o:set result="concat($result, substring-before($input, \' \'))"/>\n'
                '          <o:set input="substring-after($input, \' \')"/>\n'
                '        </o:while>\n'
                '        <o:return select="concat($result, $input)"/>\n'
                '      </o:do>\n'
                '    </o:function>\n'
                '  </o:type>\n'
                '  <o:set instance="StringManipulator()"/>\n'
                '  <o:eval select="$instance.removeSpaces(\'o XML lab\')"/>\n'
                '</o:program>',
                'oXMLlab',
            ),
            (
                '<o:program xmlns:o="http://www.o-xml.org/o">\n'
                '  <o:set a="6" b="7"/>\n'
                '  <o:if test="$a * $b = 42">\n'
                '    <o:then><o:out select="$a * $b"/></o:then>\n'
                '    <o:else><o:out select="0"/></o:else>\n'
                '  </o:if>\n'
                '</o:program>',
                '42',
            ),
            (
                '<o:program xmlns:o="http://www.o-xml.org/o">\n'
                '  <o:set i="1" sum="0"/>\n'
                '  <o:while test="$i &lt;= 5">\n'
                '    <o:set sum="$sum + $i" i="$i + 1"/>\n'
                '  </o:while>\n'
                '  <o:out select="concat(\'S=\', string($sum))"/>\n'
                '</o:program>',
                'S=15',
            ),
        ],
    ),
    'harlan65020': (
        'python',
        ['-B', '/tools/exp65020a.py', 'harlan65020'],
        'github.com/eholk/harlan',
        [
            (
                '(module\n'
                '  (define (squares n)\n'
                '    (kernel ((i (iota n)))\n'
                '      (* (+ i 1) (+ i 1))))\n'
                '  (define (main)\n'
                '    (let* ((sq (squares 5))\n'
                '           (tot (reduce + sq)))\n'
                '      (println "sum=" tot))\n'
                '    (return 0)))',
                'sum=55\n',
            ),
            (
                '(let ((xs (kernel ((a (iota 4)) (b (vector 10 20 30 40))) (+ a b))))\n'
                '  (print (vector-ref xs 2) ":" (reduce max xs)))',
                '32:43',
            ),
            (
                '(define (fact n) (if (<= n 1) 1 (* n (fact (- n 1)))))\n'
                '(print (fact 6))',
                '720',
            ),
        ],
    ),
    'ncl65020': (
        'python',
        ['-B', '/tools/exp65020a.py', 'ncl65020'],
        'github.com/NCAR/ncl',
        [
            (
                'begin\n'
                '  x = ispan(1, 5, 1)\n'
                '  x@units = "m"\n'
                '  y = x * 2 + 1\n'
                '  print(sum(y))\n'
                '  print(x@units)\n'
                'end',
                '35\nm\n',
            ),
            (
                'function sq(v)\n'
                'begin\n'
                '  return(v * v)\n'
                'end\n'
                'begin\n'
                '  a = (/2, 4, 6/)\n'
                '  b = sq(a)\n'
                '  print(b)\n'
                'end',
                '4 16 36\n',
            ),
            (
                'begin\n'
                '  s = 0\n'
                '  do k = 1, 4\n'
                '    if (k .gt. 2) then\n'
                '      s = s + k\n'
                '    end if\n'
                '  end do\n'
                '  asciiwrite("-", sprinti("res=%d", s))\n'
                'end',
                'res=7',
            ),
        ],
    ),
    'pict65020': (
        'python',
        ['-B', '/tools/exp65020a.py', 'pict65020'],
        'en.wikipedia.org/wiki/Pict_(programming_language)',
        [
            (
                '(\n'
                '  new c : ^String\n'
                '  |\n'
                '  c?msg = print !msg\n'
                '  |\n'
                '  c !"Hello pi-calculus"\n'
                ')',
                'Hello pi-calculus\n',
            ),
            (
                '(\n'
                '  def addp [x y r] = r !(x + y)\n'
                '  |\n'
                '  new res : ^Int\n'
                '  |\n'
                '  addp ![19 23 res]\n'
                '  |\n'
                '  res?ans = printi !ans\n'
                ')',
                '42\n',
            ),
            (
                '(\n'
                '  val a = 6 in\n'
                '  val b = 7 in\n'
                '  if (a * b == 42) then pr !"OK" else pr !"ERR"\n'
                ')',
                'OK',
            ),
        ],
    ),
}

bad = {
    'forsp65020': 'unknown_symbol_xyz print',
    'latino65020': 'si verdadero\n  escribir("missing fin")',
    'oxml65020': '<o:program><o:unknown/></o:program>',
    'harlan65020': '(module (define (main) (reduce + (vector))))',
    'ncl65020': 'begin\n  x = 1 / 0\nend',
    'pict65020': 'new c : ^Int | c !"unclosed',
}

def register(reg):
    for k, (vm, args, ref, tests) in _SPECS.items():
        reg(k, vm, args, tests, ref)
