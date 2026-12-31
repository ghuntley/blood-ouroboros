D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(code, raw, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(code, str) and code.isascii() and code.count(D) == 1
    out = Source(code)
    out.raw = raw
    out.k = k
    return out


def _esc_c(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def _esc_cig(s):
    return _esc_c(s).replace('$', '\\$')


# ---------------------------------------------------------------------------
# 1. TortLanguage (https://github.com/Tort1k558/TortLanguage)
# ---------------------------------------------------------------------------

def emit_tort(raw):
    if not raw.endswith('\n'):
        raise ValueError('TortLanguage print() requires trailing LF')
    left, right = raw[:-1].split(D)
    code = (
        'def main()\n'
        '{\n'
        f'    print("{_esc_c(left)}{D}{_esc_c(right)}");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(code, raw, 'tort82006')


# ---------------------------------------------------------------------------
# 2. Sekver (https://github.com/PumpedSardines/Sekver)
# ---------------------------------------------------------------------------

def emit_sekver(raw):
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        fn = 'std::print_ln'
    else:
        left, right = raw.split(D)
        fn = 'std::print'
    code = (
        'imp std frm "std";\n\n'
        'func main(): emp {\n'
        f'    {fn}("{_esc_c(left)}{D}{_esc_c(right)}");\n'
        '}\n'
    )
    return _make_source(code, raw, 'sekver82006')


# ---------------------------------------------------------------------------
# 3. cig-script (https://github.com/otmof-ops/cig-script)
# ---------------------------------------------------------------------------

def emit_cigscript(raw):
    if not raw.endswith('\n'):
        raise ValueError('cig-script exhale requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'exhale "{_esc_cig(left)}{D}{_esc_cig(right)}"\n'
    return _make_source(code, raw, 'cigscript82006')


# ---------------------------------------------------------------------------
# 4. echelon (https://github.com/r-d0s/echelon)
# ---------------------------------------------------------------------------

def emit_echelon(raw):
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        op = 'puts'
    else:
        left, right = raw.split(D)
        op = 'put_s'
    code = (
        '_start:\n'
        f'    "{_esc_c(left)}{D}{_esc_c(right)}" {op}\n'
    )
    return _make_source(code, raw, 'echelon82006')


# ---------------------------------------------------------------------------
# 5. batt (https://github.com/Guad/batt)
# ---------------------------------------------------------------------------

def emit_batt(raw):
    if raw.endswith('\n'):
        left, right = raw[:-1].split(D)
        op = 'println'
    else:
        left, right = raw.split(D)
        op = 'print'
    code = f'"{_esc_c(left)}{D}{_esc_c(right)}" {op}\n'
    return _make_source(code, raw, 'batt82006')


# ---------------------------------------------------------------------------
# 6. meesa (https://github.com/jataggart/meesa)
# ---------------------------------------------------------------------------

def emit_meesa(raw):
    if not raw.endswith('\n'):
        raise ValueError('meesa Mesa say requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'Mesa say "{_esc_c(left)}{D}{_esc_c(right)}"\n'
    return _make_source(code, raw, 'meesa82006')


# ---------------------------------------------------------------------------
# 7. GariIDE (https://github.com/YusufKoc05/GariIDE)
# ---------------------------------------------------------------------------

def emit_gari(raw):
    if not raw.endswith('\n'):
        raise ValueError('GariIDE doktur() requires trailing LF')
    left, right = raw[:-1].split(D)
    code = (
        'basla_gari() {\n'
        f'    doktur("{_esc_c(left)}{D}{_esc_c(right)}");\n'
        '    dondur_gari 0;\n'
        '}\n'
    )
    return _make_source(code, raw, 'gari82006')


# ---------------------------------------------------------------------------
# 8. Cindustry (https://github.com/own-mind/Cindustry)
# ---------------------------------------------------------------------------

def emit_cindustry(raw):
    left, right = raw.split(D)
    code = (
        'use message1;\n'
        'void main() {\n'
        f'    print("{_esc_c(left)}{D}{_esc_c(right)}", message1);\n'
        '    stop();\n'
        '}\n'
    )
    return _make_source(code, raw, 'cindustry82006')


# ---------------------------------------------------------------------------
# Host wrappers (js_wrap / py_wrap)
# ---------------------------------------------------------------------------

def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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


def js_wrap(t):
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
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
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
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'tort82006': emit_tort,
    'sekver82006': emit_sekver,
    'cigscript82006': emit_cigscript,
    'echelon82006': emit_echelon,
    'batt82006': emit_batt,
    'meesa82006': emit_meesa,
    'gari82006': emit_gari,
    'cindustry82006': emit_cindustry,
}

labels = {
    'tort82006': ['TortLanguage', 'LLVM-style Python/C++ hybrid with def/cast<T>/while/print / QuickJS WASI'],
    'sekver82006': ['Sekver', 'Typed Rust-hosted language with imp std/func/var/while/std::print_ln / QuickJS WASI'],
    'cigscript82006': ['cig-script', 'Journaled scripting language with stick/roll/pull/pack/burn/try/exhale / QuickJS WASI'],
    'echelon82006': ['echelon', 'x86-64 RPN stack language with func:/_start:/call_func/puts/print_i / QuickJS WASI'],
    'batt82006': ['batt', 'Forth/RPN stack language with proc/end/@word/dip/if/println / QuickJS WASI'],
    'meesa82006': ['meesa', 'Gungan-syntax imperative language with Mesa say/keep/tink/zoom zoom/fella / QuickJS WASI'],
    'gari82006': ['GariIDE', 'Aegean-Turkish typed language with basla_gari/kalip_gari/bak_hele/doktur / QuickJS WASI'],
    'cindustry82006': ['Cindustry', 'C-like Mindustry language with cycling main()/stop()/use/global/cell1[] / QuickJS WASI'],
}

refs = {
    'tort82006': 'https://github.com/Tort1k558/TortLanguage',
    'sekver82006': 'https://github.com/PumpedSardines/Sekver',
    'cigscript82006': 'https://github.com/otmof-ops/cig-script',
    'echelon82006': 'https://github.com/r-d0s/echelon',
    'batt82006': 'https://github.com/Guad/batt',
    'meesa82006': 'https://github.com/jataggart/meesa',
    'gari82006': 'https://github.com/YusufKoc05/GariIDE',
    'cindustry82006': 'https://github.com/own-mind/Cindustry',
}

tests = {
    'tort82006': [
        (
            'def sum(int a,int b) { return a + b; }\n'
            'def fact(int a) {\n'
            '    if a == 0 or a == 1: { return 1; }\n'
            '    else: { return fact(a-1) * a; }\n'
            '}\n'
            'def double div(double a,double b);\n'
            'def main() {\n'
            '    int a = 2,b = -1;\n'
            '    int c = cast<int>(a or b)+4;\n'
            '    print(c);\n'
            '    while b < 5: {\n'
            '        if b == 2: { b++; continue; }\n'
            '        print(b);\n'
            '        b++;\n'
            '    }\n'
            '    print(fact(6));\n'
            '    print(2|1);\n'
            '    print(10.0 ** 5.0);\n'
            '    print(sum(10, 5));\n'
            '    print(div(9.0, 2.0));\n'
            '    print("Hello World!");\n'
            '    return c;\n'
            '}\n'
            'def double div(double a,double b) { return a / b; }\n',
            '5\n-1\n0\n1\n3\n4\n720\n3\n100000\n15\n4.5\nHello World!\n',
        ),
        (
            'def fib(int n) {\n'
            '    if n <= 1: { return n; }\n'
            '    return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'def main() {\n'
            '    int i = 0;\n'
            '    while i < 7: {\n'
            '        print(fib(i));\n'
            '        i++;\n'
            '    }\n'
            '    return 0;\n'
            '}\n',
            '0\n1\n1\n2\n3\n5\n8\n',
        ),
        (
            'def main() {\n'
            '    int x = 10;\n'
            '    x += 5;\n'
            '    x *= 2;\n'
            '    print(x - 3);\n'
            '    print("a\\tb\\"c\\\\d");\n'
            '    return 0;\n'
            '}\n',
            '27\na\tb"c\\d\n',
        ),
    ],
    'sekver82006': [
        (
            'imp std frm "std";\n'
            'func main(): emp {\n'
            '    var my_variable: str = "Hello World";\n'
            '    var i: num = 0;\n'
            '    while i < 3 {\n'
            '        std::print_ln(my_variable);\n'
            '        i += 1;\n'
            '    }\n'
            '}\n',
            'Hello World\nHello World\nHello World\n',
        ),
        (
            'imp std frm "std";\n'
            'func fact(n: num): num {\n'
            '    if n <= 1 {\n'
            '        return 1;\n'
            '    } else {\n'
            '        return n * fact(n - 1);\n'
            '    }\n'
            '}\n'
            'func main(): emp {\n'
            '    var res: num = fact(5);\n'
            '    std::print_ln(std::to_str(res));\n'
            '}\n',
            '120\n',
        ),
        (
            'imp std frm "std";\n'
            'func main(): emp {\n'
            '    var prefix: str = "val=";\n'
            '    var n: num = 10;\n'
            '    n -= 3;\n'
            '    n *= 6;\n'
            '    std::print(prefix);\n'
            '    std::print_ln(std::to_str(n));\n'
            '}\n',
            'val=42\n',
        ),
    ],
    'cigscript82006': [
        (
            'stick items = ["fix bug", "docs", "fix test"]\n'
            'stick fixes = items.filter(pack(s) => s.contains("fix"))\n'
            'exhale "count=${fixes.len()}"\n'
            'for x in fixes {\n'
            '    exhale x.upper()\n'
            '}\n',
            'count=2\nFIX BUG\nFIX TEST\n',
        ),
        (
            'roll acc = 0\n'
            'burn unlit {\n'
            '    acc = 999\n'
            '    exhale "should not run"\n'
            '}\n'
            'burn {\n'
            '    acc = 10\n'
            '}\n'
            'try {\n'
            '    cough "bad_hop"\n'
            '} ashtray e {\n'
            '    exhale "caught:${e}:${acc}"\n'
            '}\n',
            'caught:bad_hop:10\n',
        ),
        (
            'pull fact(n) {\n'
            '    if n <= 1 { snuff 1 }\n'
            '    snuff n * fact(n - 1)\n'
            '}\n'
            'stick m = {a: fact(4), b: fact(5)}\n'
            'exhale "${m.a},${m[\'b\'] if 0 else m.b}"\n'
            ''.replace("m['b'] if 0 else m.b", "m[\"b\"]"),
            '24,120\n',
        ),
    ],
    'echelon82006': [
        (
            'func: square_it\n'
            '    dup *\n'
            '    return\n\n'
            '_start:\n'
            '    "hello world" puts\n'
            '    9 int square_it call_func print_i\n',
            'hello world\n81\n',
        ),
        (
            'func: fact\n'
            '    dup 1 <= if\n'
            '        drop 1 return\n'
            '    else\n'
            '        dup 1 - fact call_func *\n'
            '    endif\n'
            '    return\n\n'
            '_start:\n'
            '    6 fact call_func print_i\n',
            '720\n',
        ),
        (
            '_start:\n'
            '    var s\n'
            '    0 set s\n'
            '    var i\n'
            '    1 set i\n'
            '    while get i 5 <= do\n'
            '        get s get i + set s\n'
            '        get i 1 + set i\n'
            '    endwhile\n'
            '    get s print_i\n'
            '    "done" puts\n',
            '15\ndone\n',
        ),
    ],
    'batt82006': [
        (
            'proc fibonacci\n'
            '    dup 50 > @end if\n'
            '    dup\n'
            '    @+ swap\n'
            '    dip\n'
            '    swap\n'
            '    dup println\n'
            '    fibonacci\n'
            'end\n'
            '1 println 1 println\n'
            '1 1 fibonacci\n',
            '1\n1\n2\n3\n5\n8\n13\n21\n34\n55\n',
        ),
        (
            'proc sq\n'
            '    dup *\n'
            'end\n'
            '3 4 @sq swap dip + println\n',
            '13\n',
        ),
        (
            '"Good morning " "BATT" + println\n'
            '10 3 - 6 * println\n',
            'Good morning BATT\n42\n',
        ),
    ],
    'meesa82006': [
        (
            'Da podrace Fibonacci function\n'
            'Mesa mek a fella jarjar wiv fella\n'
            '    Mesa tink fella less den 2\n'
            '        Mesa mek dis fella\n'
            '    Mesa finish\n'
            '    Mesa keep Mesa take away fella 1 in yousa\n'
            '    Mesa keep Mesa take away fella 2 in wesa\n'
            '    Mesa keep Mesa call jarjar yousa in binks\n'
            '    Mesa keep Mesa call jarjar wesa in dings\n'
            '    Mesa mek dis Mesa add binks dings\n'
            'Mesa finish\n'
            'Mesa say Mesa call jarjar 7\n',
            '13\n',
        ),
        (
            'Mesa zoom zoom zoom from 1 to 5\n'
            '    Mesa tink Mesa leftover zoom 3 de same as 0\n'
            '        Mesa say "Fizz"\n'
            '    Mesa or else\n'
            '        Mesa else tink zoom de same as 5\n'
            '            Mesa say "Buzz"\n'
            '        Mesa or else\n'
            '            Mesa say zoom\n'
            '    Mesa finish\n'
            'Mesa finish\n',
            '1\n2\nFizz\n4\nBuzz\n',
        ),
        (
            'Mesa keep Mesa mek a list of 3 30 10 20 in tings\n'
            'Mesa push 5 in tings\n'
            'Mesa keep Mesa line up tings in wesa\n'
            'Mesa keep Mesa mek a stash wiv "king" "boss" in binks\n'
            'Mesa put "padme" in binks at "queen"\n'
            'Mesa say Mesa join Mesa grab "queen" from binks "-" Mesa grab 0 from wesa\n',
            'padme-5\n',
        ),
    ],
    'gari82006': [
        (
            'sabit laf BOLGE = "Ege";\n'
            'kalip_gari Zeybek { laf isim; tamsayi yas; }\n'
            'fonksiyon_gari tamsayi faktoriyel(tamsayi n) {\n'
            '    dondur_gari (n <= 1) ? 1 : (n * faktoriyel(n - 1));\n'
            '}\n'
            'basla_gari() {\n'
            '    Zeybek efe;\n'
            '    efe.isim = "Ali";\n'
            '    efe.yas = 28;\n'
            '    dizi_gari tamsayi sayilar = [30, 10, 20];\n'
            '    ekle_gari(sayilar, 40);\n'
            '    sirala_gari(sayilar);\n'
            '    tamsayi toplam = 0;\n'
            '    gez_gari (tamsayi s : sayilar) { toplam += s; }\n'
            '    doktur(BOLGE + ":" + efe.isim + ":" + lafa_cevir(toplam) + ":" + lafa_cevir(faktoriyel(5)));\n'
            '    dene_gari {\n'
            '        firlat_gari("tamam");\n'
            '    } yakala_gari (laf b) {\n'
            '        doktur("yak:" + b);\n'
            '    }\n'
            '    dondur_gari 0;\n'
            '}\n',
            'Ege:Ali:100:120\nyak:tamam\n',
        ),
        (
            'basla_gari() {\n'
            '    cevir_gari (tamsayi i = 1; i <= 4; i++) {\n'
            '        bak_hele (i) {\n'
            '            olursa 2: doktur("iki"); kir_gari;\n'
            '            olursa 4: doktur("dort"); kir_gari;\n'
            '            hicbiri: doktur(lafa_cevir(i));\n'
            '        }\n'
            '    }\n'
            '    dondur_gari 0;\n'
            '}\n',
            '1\niki\n3\ndort\n',
        ),
        (
            'basla_gari() {\n'
            '    tamsayi x = 0;\n'
            '    bi_yap_hele {\n'
            '        x += 3;\n'
            '    } oldukca (x < 9);\n'
            '    doktur(lafa_cevir(x));\n'
            '    dondur_gari 0;\n'
            '}\n',
            '9\n',
        ),
    ],
    'cindustry82006': [
        (
            'use message1;\n'
            'global number counter = 0;\n'
            'void main() {\n'
            '    counter += 1;\n'
            '    print(counter, message1);\n'
            '    if (counter >= 3) {\n'
            '        stop();\n'
            '    }\n'
            '}\n',
            '123',
        ),
        (
            'use message1;\n'
            'use cell1 as memory;\n'
            'import math;\n'
            'enum Mode { ACC, DONE }\n'
            'void main() {\n'
            '    for (number i = 0; i < 4; i += 1) {\n'
            '        memory[i] = i * i;\n'
            '    }\n'
            '    number s = memory[2] + read(memory, 3);\n'
            '    Mode m = Mode.DONE;\n'
            '    print(math.floor(s + m));\n'
            '    print("\\n");\n'
            '    printFlush(message1);\n'
            '    stop();\n'
            '}\n',
            '14\n',
        ),
        (
            'use message1;\n'
            'number fact(number n) {\n'
            '    if (n <= 1) return 1;\n'
            '    return n * fact(n - 1);\n'
            '}\n'
            'void main() {\n'
            '    const number k = 5;\n'
            '    print(fact(k), message1);\n'
            '    stop();\n'
            '}\n',
            '120',
        ),
    ],
}

bad = {
    'tort82006': [
        '',
        'def foo() { print(1); }\n',
        'def main() { print(1 / 0); return 0; }\n',
        'def main() { print(missing_var); return 0; }\n',
    ],
    'sekver82006': [
        '',
        'func main(): emp { std::print_ln("no import"); }\n',
        'imp std frm "std"; func main(): emp { var x: num = "wrong"; }\n',
        'imp std frm "std"; func main(): emp { var x: num = 1 / 0; }\n',
    ],
    'cigscript82006': [
        '',
        'stick x = 1\nx = 2\n',
        'cough "unhandled"\n',
        'exhale 1 / 0\n',
    ],
    'echelon82006': [
        '',
        '_start:\n    puts\n',
        '_start:\n    missing_fn call_func\n',
        '_start:\n    10 0 / print_i\n',
    ],
    'batt82006': [
        '',
        'println\n',
        'proc broken 1 +\n',
        '10 0 / println\n',
    ],
    'meesa82006': [
        '',
        'Mesa keep 1 in english_var\n',
        'Mesa tink 1 de same as 1\n    Mesa say "unclosed"\n',
        'Mesa say Mesa split clean 1 0\n',
    ],
    'gari82006': [
        '',
        'basla_gari() { sabit tamsayi x = 1; x = 2; }\n',
        'basla_gari() { firlat_gari("boom"); }\n',
        'basla_gari() { doktur(1 / 0); }\n',
    ],
    'cindustry82006': [
        '',
        'void main() { print("undeclared", message1); stop(); }\n',
        'use message1;\nvoid main() { const number x = 1; x = 2; stop(); }\n',
        'use message1;\nvoid main() { number x = 1; }\n',
    ],
}


def register(reg):
    for k in wrap:
        ts = tests[k]
        assert len(ts) >= 3 and all(len(set(col)) >= 2 for col in zip(*ts)), k
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp82006a_{k}.js'], ts, refs[k])
