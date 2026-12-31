"""Builder module for Wave 660 Lane 17 (exp66017): 7 distinct languages."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_ruby_dq(s):
    return _esc_dq(s).replace('#{', '\\#{')


def _esc_prolog_sq(s):
    parts = []
    buf = []

    def flush():
        if buf:
            parts.append("write('" + ''.join(buf) + "')")
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '\\':
            buf.append('\\\\')
        elif ch == "'":
            buf.append("''")
        elif o < 32 or o >= 127:
            flush()
            parts.append(f'put({o})')
        else:
            buf.append(ch)
    flush()
    return parts


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_haml(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('- haml_concat "' + _esc_ruby_dq(c) + '"\n')
    parts.append('- haml_concat "' + D + '"\n')
    for c in _chunk(right):
        parts.append('- haml_concat "' + _esc_ruby_dq(c) + '"\n')
    return _make_source(raw, ''.join(parts), 'haml66017')


def emit_euslisp(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('(princ "' + _esc_dq(c) + '")\n')
    parts.append('(princ "' + D + '")\n')
    for c in _chunk(right):
        parts.append('(princ "' + _esc_dq(c) + '")\n')
    return _make_source(raw, ''.join(parts), 'euslisp66017')


def emit_mocklisp(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('(send-string-to-terminal "' + _esc_dq(c) + '")\n')
    parts.append('(send-string-to-terminal "' + D + '")\n')
    for c in _chunk(right):
        parts.append('(send-string-to-terminal "' + _esc_dq(c) + '")\n')
    return _make_source(raw, ''.join(parts), 'mocklisp66017')


def emit_csprolog(raw):
    left, right = raw.split(D)
    goals = []
    for c in _chunk(left, 32768):
        goals.extend(_esc_prolog_sq(c))
    goals.append(f"write('{D}')")
    for c in _chunk(right, 32768):
        goals.extend(_esc_prolog_sq(c))
    return _make_source(raw, ':- ' + ',\n   '.join(goals) + '.\n', 'csprolog66017')


def emit_srecode(raw):
    left, right = raw.split(D)
    need_lb = '{{' in left or '{{' in right
    need_dash = any(ln.strip() == '----' for ln in (left + right).split('\n'))

    def enc(s):
        if need_lb:
            s = s.replace('{{', '{{LB}}')
        if need_dash:
            s = '\n'.join(
                ln.replace('----', '{{DASH}}---', 1) if ln.strip() == '----' else ln
                for ln in s.split('\n')
            )
        return s

    hdr = []
    if need_lb:
        hdr.append('set LB "{{"\n')
    if need_dash:
        hdr.append('set DASH "-"\n')
    body = enc(left) + D + enc(right)
    return _make_source(raw, ''.join(hdr) + 'template main\n----\n' + body + '\n----\n', 'srecode66017')


def emit_comby(raw):
    left, right = raw.split(D)
    has_hole = ':[' in left or ':[' in right
    if has_hole:
        l_enc = left.replace(':[', ':[c][')
        r_enc = right.replace(':[', ':[c][')
        match_val = ':[c~:]'
        input_val = ':'
    else:
        l_enc = left
        r_enc = right
        match_val = ':[_]'
        input_val = ''
    rew_str = '"' + _esc_dq(l_enc) + D + _esc_dq(r_enc) + '"'
    src = f'match = "{match_val}"\ninput = "{input_val}"\nrewrite = {rew_str}\n'
    return _make_source(raw, src, 'comby66017')


def emit_mavo(raw):
    left, right = raw.split(D)
    parts = []
    for c in _chunk(left):
        parts.append('["' + _esc_dq(c) + '"]')
    parts.append(D)
    for c in _chunk(right):
        parts.append('["' + _esc_dq(c) + '"]')
    return _make_source(raw, ''.join(parts), 'mavo66017')


wrap = {
    'haml66017': emit_haml,
    'euslisp66017': emit_euslisp,
    'mocklisp66017': emit_mocklisp,
    'csprolog66017': emit_csprolog,
    'srecode66017': emit_srecode,
    'comby66017': emit_comby,
    'mavo66017': emit_mavo,
}


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


SPECS = {
    'haml66017': (
        'HAML',
        'Ruby HTML Abstraction Markup Language with indentation nesting, CSS selectors, =/!=/- blocks, filters and haml_concat / QuickJS',
        'https://github.com/haml/haml',
        [
            # 1. Doctype, CSS id/class shorthand, Ruby each loop & HTML escaping
            (
                '!!! 5\n'
                '%ul#items.list\n'
                '  - [1, 2, 3].each do |n|\n'
                '    %li{data: "x"}= n * 10\n',
                "<!DOCTYPE html>\n"
                "<ul id='items' class='list'>\n"
                "  <li data='x'>10</li>\n"
                "  <li data='x'>20</li>\n"
                "  <li data='x'>30</li>\n"
                "</ul>\n",
            ),
            # 2. Conditionals, silent comment, HTML escaping vs unescaped !=, interpolation
            (
                '-# silent comment ignored\n'
                '- user = "A & B"\n'
                '- admin = true\n'
                '.card\n'
                '  - if admin\n'
                '    %p= user\n'
                '    %span!= "<b>ok</b>"\n'
                '  - else\n'
                '    %p guest\n'
                '  %br/\n',
                "<div class='card'>\n"
                "  <p>A &amp; B</p>\n"
                "  <span><b>ok</b></span>\n"
                "  <br />\n"
                "</div>\n",
            ),
            # 3. :plain and :css filters + whitespace removal <
            (
                '- x = 6\n'
                '%p< Hello #{x * 7}\n'
                ':plain\n'
                '  raw=#{x}\n',
                "<p>Hello 42</p>\n"
                "raw=6\n",
            ),
            (
                emit_haml('a"b#{1}c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b#{1}c\nd\nZ',
            ),
        ],
        '%div\n  %p hello\n %span bad_indent\n',
    ),
    'euslisp66017': (
        'EusLisp Robot Programming Language',
        'Matsui/ETL object-oriented robot Lisp with defclass/defmethod, send, #f/#i/#2f vectors/matrices and coordinates / QuickJS',
        'https://en.wikipedia.org/wiki/EusLisp_Robot_Programming_Language',
        [
            # 1. Single-inheritance defclass / defmethod / send / send-super
            (
                '(defclass point2d :super object :slots (x y))\n'
                '(defmethod point2d\n'
                '  (:init (nx ny) (setq x nx y ny) self)\n'
                '  (:norm2 () (+ (* x x) (* y y))))\n'
                '(defclass point3d :super point2d :slots (z))\n'
                '(defmethod point3d\n'
                '  (:init (nx ny nz) (send-super :init nx ny) (setq z nz) self)\n'
                '  (:norm2 () (+ (send-super :norm2) (* z z))))\n'
                '(let ((p (instance point3d :init 3 4 12)))\n'
                '  (format t "n2=~D~%" (send p :norm2)))\n',
                'n2=169\n',
            ),
            # 2. Float-vectors #f(), cross product v*, dot product v., coordinates :translate/:transform-vector
            (
                '(let* ((a #f(1 0 0))\n'
                '       (b #f(0 1 0))\n'
                '       (c (v* a b))\n'
                '       (cs (make-coords :pos #f(10 20 30))))\n'
                '  (send cs :translate #f(1 2 3))\n'
                '  (format t "~A|~A~%" c (send cs :transform-vector #f(0 0 1))))\n',
                '#f(0 0 1)|#f(11 22 34)\n',
            ),
            # 3. Recursive defun + mapcar + matrix m*
            (
                '(defun fact (n) (if (<= n 1) 1 (* n (fact (- n 1)))))\n'
                '(let ((m (m* #2f((1 2) (3 4)) #2f((2 0) (1 2)))))\n'
                '  (format t "~A|~D" (mapcar #\'fact \'(3 4)) (round (aref m 1 1))))\n',
                '(6 24)|8',
            ),
            (
                emit_euslisp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(let ((x 1)\n',
    ),
    'mocklisp66017': (
        'Mock Lisp',
        'Gosling Emacs 1981 imperative Mocklisp with strings/integers only, editor buffer, defun, setq, while and send-string-to-terminal / QuickJS',
        'https://en.wikipedia.org/wiki/Mocklisp',
        [
            # 1. Gosling (defun (name ...)) with (arg n) + (nargs) + multi-branch (if ...)
            (
                '(defun (classify\n'
                '  (setq v (arg 1))\n'
                '  (if (< v 0) "neg"\n'
                '      (= v 0) "zero"\n'
                '      "pos")))\n'
                '(message (classify -3) "," (classify 0) "," (classify 9))\n',
                'neg,zero,pos\n',
            ),
            # 2. Editor buffer manipulation with insert-string, beginning-of-file, set-mark, save-excursion
            (
                '(switch-to-buffer "scratch")\n'
                '(insert-string "hello world")\n'
                '(beginning-of-file)\n'
                '(forward-character 6)\n'
                '(set-mark)\n'
                '(end-of-file)\n'
                '(setq tail (region-to-string))\n'
                '(save-excursion\n'
                '  (beginning-of-file)\n'
                '  (insert-string ">> "))\n'
                '(send-string-to-terminal (concat tail ":" (dot) ":" (buffer-size)))\n',
                'world:12:14',
            ),
            # 3. while loop + char literal 'A' + substr
            (
                '(setq i 1 s "")\n'
                '(while (<= i 4)\n'
                '  (setq s (concat s (char-to-string (+ \'A\' (- i 1)))))\n'
                '  (setq i (+ i 1)))\n'
                '(send-string-to-terminal (concat s ":" (substr s 2 2)))\n',
                'ABCD:BC',
            ),
            (
                emit_mocklisp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(setq x (cons 1 2))\n',
    ),
    'csprolog66017': (
        'CS-Prolog',
        'Futo & Kacsuk 1989 Communicating Sequential Prolog with Horn clauses, unification, cuts and new/send/wait_for CSP processes / QuickJS',
        'https://pldb.io/concepts/cs-prolog.html',
        [
            # 1. Communicating sequential processes: producer -> worker -> collector via new/send/wait_for
            (
                'worker :- wait_for(val(X), prod), Y is X * X, send(res(Y), main_0).\n'
                'producer :- send(val(7), wrk).\n'
                ':- new(worker, wrk), new(producer, prod), wait_for(res(R), wrk), write(R), nl.\n',
                '49\n',
            ),
            # 2. Horn clause unification, backtracking, list append/3 & cut !
            (
                'classify(N, pos) :- N > 0, !.\n'
                'classify(0, zero) :- !.\n'
                'classify(_, neg).\n'
                ':- append([1, 2], [3, 4], L), classify(-5, C), write(L), write(\':\'), write(C).\n',
                '[1,2,3,4]:neg',
            ),
            # 3. Recursive factorial + arithmetic comparison + put/1
            (
                'fact(0, 1) :- !.\n'
                'fact(N, F) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n'
                ':- fact(5, F), write(F), put(33).\n',
                '120!',
            ),
            (
                emit_csprolog("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\\c\nd\nZ",
            ),
        ],
        ':- new(wait_for(never_sent), stuck), wait_for(also_never).\n',
    ),
    'srecode66017': (
        'SRecode Template',
        'GNU Emacs CEDET Semantic Recoder (.srt) template language with contexts, macros, sectiondictionaries and {{#SEC}} blocks / QuickJS',
        'https://www.gnu.org/software/emacs/manual/html_node/srecode/',
        [
            # 1. Context, set macros, sectiondictionary iteration, comments
            (
                'set mode "c-mode"\n'
                'context declaration\n'
                'set FN "sum"\n'
                'sectiondictionary "ARGS"\n'
                'set TYPE "int"\n'
                'set NAME "a"\n'
                'sectiondictionary "ARGS"\n'
                'set TYPE "int"\n'
                'set NAME "b"\n'
                'template main\n'
                '"Generate C prototype."\n'
                '----\n'
                '{{! prototype }}int {{FN}}({{#ARGS}}{{TYPE}} {{NAME}};{{/ARGS}});\n'
                '----\n',
                'int sum(int a;int b;);',
            ),
            # 2. Sub-template inclusion {{>SUB}} and inverted section {{^EMPTY}}
            (
                'set TITLE "Report"\n'
                'template header\n'
                '----\n'
                '[{{TITLE}}]\n'
                '----\n'
                'template main\n'
                '----\n'
                '{{>header}} {{#ITEMS}}missing{{/ITEMS}}{{^ITEMS}}NONE{{/ITEMS}}\n'
                '----\n',
                '[Report] NONE',
            ),
            # 3. Multiple variables and escapes
            (
                'set A "X"\n'
                'set B "Y"\n'
                'template main\n'
                '----\n'
                '{{A}}->{{B}}={{A}}{{B}}\n'
                '----\n',
                'X->Y=XY',
            ),
            (
                emit_srecode('a{{b}}c\n----\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a{{b}}c\n----\nd\nZ\n',
            ),
        ],
        'template broken\n----\n{{#UNCLOSED}}hi\n----\n',
    ),
    'comby66017': (
        'comby',
        'Structural code matching and rewriting language with balanced delimiter holes (:[var]), where-rules and rewrite templates / QuickJS',
        'https://github.com/comby-tools/comby',
        [
            # 1. Balanced parentheses hole matching (doesn't cross unmatched parens or strings)
            (
                'match = "foo(:[x], :[y])"\n'
                'rewrite = "bar(:[y], :[x.UPPERCASE])"\n'
                'input = "res = foo(f(1, 2), \\"a, b\\");"\n',
                'res = bar("a, b", F(1, 2));',
            ),
            # 2. where-rule conditional + rewrite modifier .length
            (
                'match = "let :[k] = :[v];"\n'
                'rule = """where :[k] != "skip", where match :[v] { | "old(:[arg])" -> "new(:[arg])" }"""\n'
                'rewrite = "let :[k] := :[v] /*len=:[k.length]*/;"\n'
                'input = "let skip = old(1); let keep = old(42);"\n',
                'let skip = old(1); let keep := new(42) /*len=4*/;',
            ),
            # 3. Equality hole constraint :[a] == :[a]
            (
                'match = "(:[x] + :[x])"\n'
                'rewrite = "2 * :[x]"\n'
                'input = "(a + b); (z + z);"\n',
                '(a + b); 2 * z;',
            ),
            (
                emit_comby('a"b:[x]c\\d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b:[x]c\\d\nZ',
            ),
        ],
        'match = ":[unclosed"\nrewrite = "x"\ninput = "y"\n',
    ),
    'mavo66017': (
        'mavo',
        'MIT Mavo reactive HTML+MavoScript language with mv-app, property, mv-multiple, mv-if, mv-value and [expr] evaluation / QuickJS',
        'https://github.com/mavoweb/mavo',
        [
            # 1. mv-app + property + MavoScript arithmetic expression
            (
                '<div mv-app="cart"><span property="qty">3</span><span property="price">14</span><p>Total=$[qty * price]</p></div>',
                '<div mv-app="cart"><span property="qty">3</span><span property="price">14</span><p>Total=$42</p></div>',
            ),
            # 2. mv-multiple list aggregation: sum(), count(), average()
            (
                '<div mv-app="stats"><span property="n" mv-multiple>10</span><span property="n" mv-multiple>20</span><span property="n" mv-multiple>30</span><p>[sum(n)]/[count(n)]/[average(n)]</p></div>',
                '<div mv-app="stats"><span property="n" mv-multiple>10</span><span property="n" mv-multiple>20</span><span property="n" mv-multiple>30</span><p>60/3/20</p></div>',
            ),
            # 3. mv-if conditional omission + mv-value + cross-app ref & string concat &
            (
                '<div mv-app="cfg"><span property="ok">1</span><p mv-if="ok == 1">ON</p><p mv-if="ok == 0">OFF</p><em mv-value="uppercase(\'hi\') & \'!\'"></em></div>',
                '<div mv-app="cfg"><span property="ok">1</span><p mv-if="ok == 1">ON</p><em mv-value="uppercase(\'hi\') & \'!\'">HI!</em></div>',
            ),
            (
                emit_mavo('a"b[1]c<d>\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b[1]c<d>\nZ',
            ),
        ],
        '<div mv-app="bad">[1 + </div>',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp66017a_{k}.js'], tests, ref)
