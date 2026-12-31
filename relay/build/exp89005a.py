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


def emit_skald(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'var\n'
        '  s str.\n'
        'rav\n'
        'main\n'
        '  s <- "' + _escape_c_double(left) + D + _escape_c_double(right) + '".\n'
        '  out s.\n'
        'niam\n'
    )
    return _make_source(raw, prog, 'skald89005')


wrap = {
    'skald89005': emit_skald,
}


_SKALD_CTRL_1 = """\
$ Fibonacci sequence in Skald
var
  a int.
  b int.
  c int.
  count int.
rav

main
  a <- 1.
  b <- 1.
  count <- 1.
  loop do
    out a.
    if count = 7 do
      out "\\n".
      stop.
    or
      out ",".
    fi
    c <- a + b.
    a <- b.
    b <- c.
    count <- count + 1.
  pool
niam
"""

_SKALD_CTRL_2 = """\
$ Prime sieve up to 20
var
  n int.
  d int.
  is_p int.
  total int.
rav

main
  n <- 2.
  total <- 0.
  loop do
    if n > 20 do
      stop.
    fi
    d <- 2.
    is_p <- 1.
    loop do
      if d * d > n do
        stop.
      fi
      if n % d = 0 do
        is_p <- 0.
        stop.
      fi
      d <- d + 1.
    pool
    if is_p & !(n = 1) do
      total <- total + n.
      out n.
      out " ".
    fi
    n <- n + 1.
  pool
  out "sum=".
  out total.
  out "\\n".
niam
"""

_SKALD_CTRL_3 = """\
$ Arithmetic precedence, real values, and die early exit
var
  x int.
  p int.
  neg int.
  r real.
rav

main
  x <- (2 + 3) * 4 - 18 / 3 + 7 % 4.
  p <- 2 ^ 5 - 1.
  neg <- -5 + 8.
  r <- 5.5 / 2.0 + 1.25.
  if x = 17 & (p = 31 | neg = 0) do
    out x.
    out "|".
    out p.
    out "|".
    out neg.
    out "|".
    out r.
    out "\\n".
    die.
  fi
  out "unreachable\\n".
niam
"""

_SKALD_CTRL_4 = """\
$ Collatz steps and escaped strings
var
  v int.
  steps int.
  msg str.
rav

main
  v <- 6.
  steps <- 0.
  loop do
    if v = 1 do
      stop.
    fi
    if v % 2 = 0 do
      v <- v / 2.
    or
      v <- 3 * v + 1.
    fi
    steps <- steps + 1.
  pool
  msg <- "steps=\\t".
  out msg.
  out steps.
  out " \\\\done\\"ok\\"\\n".
niam
"""


SPECS = {
    'skald89005': (
        'skald',
        'Skald imperative language (var/rav, main/niam, int/real/str, <-, arithmetic/relational/logical ops, if/or/fi, loop/pool, stop/die, in/out, $ comments) / CPython WASI',
        'https://github.com/Felipalds/skald',
        [
            (_SKALD_CTRL_1, '1,1,2,3,5,8,13\n'),
            (_SKALD_CTRL_2, '2 3 5 7 11 13 17 19 sum=77\n'),
            (_SKALD_CTRL_3, '17|31|3|4.0\n'),
            (_SKALD_CTRL_4, 'steps=\t8 \\done"ok"\n'),
        ],
        [
            'var x int. rav main x <- "not_int". out x. niam\n',
            'var x int. rav main out missing_var. niam\n',
            'var x int. rav main x <- 10 / 0. out x. niam\n',
            'var x int. rav main stop. niam\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89005a.py', k], tests, ref)
