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


def _escape_wsl_single(s):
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


def emit_sunray(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "print('" + _escape_wsl_single(left) + D + _escape_wsl_single(right) + "')\n"
    return _make_source(raw, prog, 'sunray90003')


wrap = {
    'sunray90003': emit_sunray,
}


_SUNRAY_CTRL_1 = """\
# Fibonacci and escape sequence check
a = 0
b = 1
i = 0
while (i < 10)
  tmp = a + b
  a = b
  b = tmp
  i = i + 1
end
if (a == 55 and not (a <> 55))
  println('fib(10) = {}', a)
end
println('\\\\n')
"""

_SUNRAY_CTRL_2 = """\
# Math, scientific notation, and string concatenation
x = max(7, 11)
y = min(7, 11)
m = mod(47.00, 11.0)
p = pow(2, 5) - sqrt(81)
s = 'The ' + str(4) + 'th of July'
eps = 2.00600e-002
print(s)
println(' | x={} y={} m={} p={} eps={}', x, y, m, p, eps)
"""

_SUNRAY_CTRL_3 = """\
# Vector, Point, Color, Material, Sphere, World, Camera, Canvas
pi = 3.141592653589
c = Color(0.45, 1.0, 0.35)
println('The color is {}', c)
pos = (0, 1, 0)
vel = [3, 4, 0]
pos2 = pos.add(vel.normalize().multiply(10))
println('px={} py={}', pos2.x, pos2.y)
mat = Material()
mat.color = c
world = World()
world.add(Light(Point(-10, 10, -10), Color(1, 1, 1)))
world.add(Sphere(mat).scale(2, 2, 2).translate(1, 0, 0))
cam = Camera()
cam.horizontal = 40
cam.vertical = cam.horizontal / 2
cam.field_of_view = pi / 3
canvas = cam.render(world)
println('canvas={}x{}', canvas.width, canvas.height)
"""

_SUNRAY_CTRL_4 = """\
# PRNG determinism, boolean logic, and shapes
seed(328827939)
r1 = random()
r2 = random()
seed(328827939)
r1b = random()
ok = (r1 >= -1.0 and r1 <= 1.0) and (r2 >= -1.0 and r2 <= 1.0) and (r1 == r1b)
if (ok or false)
  println('prng-ok: {}', ok)
end
m = Material()
m.pattern = CheckerPattern(Color(1, 1, 1), Color(0.5, 0.5, 0.5)).scale(0.5, 0.5, 0.5)
d = Disk(m)
d.inner_radius = 0.5
cyl = Cylinder(m)
cyl.minimum = 0
cyl.maximum = 2
cyl.closed = true
println('Number' + str(42))
"""


SPECS = {
    'sunray90003': (
        'sun_ray',
        'SunRay WSL (World Scripting Language: # comments, single-quoted strings with backslash escapes, doubles, booleans, Vectors/Points, if/while..end, math/PRNG/print/println/str, scene classes) / CPython WASI',
        'https://github.com/fuersten/sun_ray',
        [
            (_SUNRAY_CTRL_1, 'fib(10) = 55.00\n\\n\n'),
            (_SUNRAY_CTRL_2, 'The 4th of July | x=11.00 y=7.00 m=3.00 p=23.00 eps=0.02\n'),
            (_SUNRAY_CTRL_3, 'The color is <Color r: 0.45 g: 1 b: 0.35>\npx=6.00 py=9.00\ncanvas=40.00x20.00\n'),
            (_SUNRAY_CTRL_4, 'prng-ok: true\nNumber42\n'),
        ],
        [
            'println("double quotes fail")\n',
            '_bad = 1\nprintln(_bad)\n',
            'if (1)\n  println(\'bad-cond\')\nend\n',
            'println(missing_var)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90003a.py', k], tests, ref)
