"""Builder module for Wave 780 Lane 47 (exp78047): Javagony."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_java_str(s):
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
            out.append('\\u%04x' % o)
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
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _emit_print_chunks(text):
    stmts = []
    for i in range(0, len(text), 16384):
        stmts.append('        System.out.print("' + _escape_java_str(text[i:i + 16384]) + '");\n')
    return stmts


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    stmts = []
    if len(left) > 16384:
        cut_l = len(left) - (len(left) % 16384 or 16384)
        stmts.extend(_emit_print_chunks(left[:cut_l]))
        left_tail = left[cut_l:]
    else:
        left_tail = left

    if len(right) > 16384:
        right_head = right[:16384]
        right_rest = right[16384:]
    else:
        right_head = right
        right_rest = ''

    stmts.append(
        '        System.out.print("'
        + _escape_java_str(left_tail)
        + D
        + _escape_java_str(right_head)
        + '");\n'
    )
    if right_rest:
        stmts.extend(_emit_print_chunks(right_rest))

    prog = (
        'public class Relay {\n'
        '    public static void main(String[] args) {\n'
        + ''.join(stmts)
        + '    }\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'javagony78047': [
        'Javagony',
        'Esoteric Java subset banning for/if/else/while/do/switch/?: (recursion + try/catch control flow) / QuickJS WASI',
    ],
}

wrap = {'javagony78047': emit}

tests = {
    'javagony78047': [
        (
            'public class Main {\n'
            '    static int fact(int n) {\n'
            '        try {\n'
            '            int g = 1 / n;\n'
            '            return n * fact(n - 1);\n'
            '        } catch (ArithmeticException e) {\n'
            '            return 1;\n'
            '        }\n'
            '    }\n'
            '    static int fib(int n) {\n'
            '        try {\n'
            '            int g1 = 1 / n;\n'
            '            int g2 = 1 / (n - 1);\n'
            '            return fib(n - 1) + fib(n - 2);\n'
            '        } catch (ArithmeticException e) {\n'
            '            return n;\n'
            '        }\n'
            '    }\n'
            '    public static void main(String[] args) {\n'
            '        System.out.println("fact(6)=" + fact(6) + ",fib(8)=" + fib(8));\n'
            '    }\n'
            '}\n',
            'fact(6)=720,fib(8)=21\n',
        ),
        (
            'class Summer {\n'
            '    int[] data;\n'
            '    Summer(int[] d) {\n'
            '        this.data = d;\n'
            '    }\n'
            '    int sumFrom(int i) {\n'
            '        try {\n'
            '            int v = this.data[i];\n'
            '            return v + sumFrom(i + 1);\n'
            '        } catch (ArrayIndexOutOfBoundsException e) {\n'
            '            return 0;\n'
            '        }\n'
            '    }\n'
            '}\n'
            'public class ArrayApp {\n'
            '    public static void main(String[] args) {\n'
            '        int[] nums = new int[]{3, 1, 4, 1, 5, 9};\n'
            '        Summer s = new Summer(nums);\n'
            '        System.out.print("sum=" + s.sumFrom(0) + ";len=" + nums.length);\n'
            '    }\n'
            '}\n',
            'sum=23;len=6',
        ),
        (
            'public class ParityFilter {\n'
            '    static String keepEvenDigits(String s, int i) {\n'
            '        try {\n'
            '            char c = s.charAt(i);\n'
            '            int d = c - \'0\';\n'
            '            String rest = keepEvenDigits(s, i + 1);\n'
            '            try {\n'
            '                int odd = 1 / (d % 2);\n'
            '                return rest;\n'
            '            } catch (ArithmeticException e) {\n'
            '                return "" + c + rest;\n'
            '            }\n'
            '        } catch (IndexOutOfBoundsException e) {\n'
            '            return "";\n'
            '        }\n'
            '    }\n'
            '    public static void main(String[] args) {\n'
            '        System.out.print(keepEvenDigits("4815162342", 0));\n'
            '    }\n'
            '}\n',
            '486242',
        ),
        (
            'public class ThrowDemo {\n'
            '    static String tag(int n) {\n'
            '        try {\n'
            '            int g = 1 / n;\n'
            '            return "[" + n + ":" + tag(n - 1) + "]";\n'
            '        } catch (ArithmeticException e) {\n'
            '            try {\n'
            '                throw new IllegalArgumentException("base");\n'
            '            } catch (IllegalArgumentException ex) {\n'
            '                return ex.getMessage();\n'
            '            } finally {\n'
            '                System.out.print("!");\n'
            '            }\n'
            '        }\n'
            '    }\n'
            '    public static void main(String[] args) {\n'
            '        System.out.print(tag(2));\n'
            '    }\n'
            '}\n',
            '![2:[1:base]]',
        ),
    ],
}

bad = {
    'javagony78047': (
        'public class BadIf {\n'
        '    public static void main(String[] args) {\n'
        '        int x = 1;\n'
        '        if (x == 1) {\n'
        '            System.out.println("forbidden");\n'
        '        }\n'
        '    }\n'
        '}\n'
    ),
}


def register(reg):
    reg(
        'javagony78047',
        'qjs',
        ['--std', '--script', '/tools/exp78047a_javagony78047.js'],
        tests['javagony78047'],
        'https://esolangs.org/wiki/Javagony',
    )
