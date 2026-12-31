D = '__INSERT_TABLE__'

class Source(str):
    pass

def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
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

def _escape_hpp_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    stmts = []
    for i in range(0, len(left), 8192):
        stmts.append('    Console::Write("' + _escape_hpp_str(left[i:i+8192]) + '");')
    stmts.append('    Console::Write("' + D + '");')
    for i in range(0, len(right), 8192):
        stmts.append('    Console::Write("' + _escape_hpp_str(right[i:i+8192]) + '");')
    prog = 'class Program {\n  static void main() {\n' + '\n'.join(stmts) + '\n  }\n}\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'hpp64016': ['H++', 'Harold Marzan H++ (HCC) C++/C#/Java OOP language (namespace, class, property get/set, virtual, try/catch) / QuickJS WASI'],
}

wrap = {'hpp64016': emit}

tests = {
    'hpp64016': [
        (
            'namespace App {\n  class Shape { public: virtual int Area() { return 0; } }\n  class Rect : Shape {\n    int w; int h;\n    public: Rect(int ww, int hh) { w = ww; h = hh; }\n    override int Area() { return w * h; }\n  }\n  class Main {\n    static void main() {\n      Rect r = new Rect(6, 7);\n      Console::WriteLine(r->Area());\n    }\n  }\n}\n',
            '42\n',
        ),
        (
            'class Box {\n  int val;\n  public: property int Value { get { return val; } set { val = value * 2; } }\n}\nvoid main() {\n  Box b = new Box();\n  b.Value = 15;\n  Console::Write(b.Value);\n}\n',
            '30',
        ),
        (
            'void main() {\n  try {\n    throw "caught";\n  } catch (string msg) {\n    Console::Write(msg);\n  }\n}\n',
            'caught',
        ),
    ],
}

bad = {
    'hpp64016': 'void main() { Console::Write(missingVar); }\n',
}

def register(reg):
    reg(
        'hpp64016',
        'qjs',
        ['--std', '--script', '/tools/exp64016f_hpp64016.js'],
        tests['hpp64016'],
        'github.com/hmarzan/HCC',
    )
