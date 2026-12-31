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


def _escape_lake_str(s):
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


def emit_lake(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        '+std.io.{ print }\n'
        'main is { _ -> { print("'
        + _escape_lake_str(left)
        + D
        + _escape_lake_str(right)
        + '") } }\n'
    )
    return _make_source(raw, prog, 'lake87041')


wrap = {
    'lake87041': emit_lake,
}


_LAKE_CTRL_1 = """\
-- Cooperative processes, @rt(rt_write), and pid/wait message passing
@rt(rt_write)
+std.io.{ println }

worker is {
  s str -> {
    rt_write(1 s 7)
  }
}

receiver is {
  _ i64.0 -> {
    wait {
      n i64 -> {
        rt_write(1 "got=" 4)
        println(n)
      }
    }
  }
}

main is {
  n i64.0 -> {
    let p pid = receiver()
    worker("task 0\\n")
    worker("task 1\\n")
    p(42)
  }
}
"""

_LAKE_CTRL_2 = """\
-- Records, destructuring, dot-access, default params, arithmetic and bitwise ops
+std.io.{ print println }
+std.math.{ abs mod }

Greeting is {
  who   buf
  count i64
}

main is {
  msg str."ok" -> {
    let g = Greeting("lake" 3)
    let { who count } = g
    let v = (((count + 5) * 4) - 2) / 3
    let b = ((v << 2) | 3) ^ 5
    let m = mod(abs(0 - 17) 5)
    print(msg)
    print(":")
    print(who)
    print(":")
    println(g.count)
    println(v)
    println(b)
    println(m)
  }
}
"""

_LAKE_CTRL_3 = """\
-- Generic enums, generic machines, and exhaustive when pattern matching
+std.io.{ println }

Option[T] is enum {
  Some(T)
  None
}

Result[T E] is enum {
  Ok(T)
  Err(E)
}

unwrap_or[T] is {
  o Option[T] d T -> ret T {
    when o {
      Some(v) -> { ret v }
      None    -> { ret d }
    }
  }
}

unwrap_res is {
  r Result[i64 buf] -> ret i64 {
    when r {
      Ok(n)  -> { ret n }
      Err(_) -> { ret 0 - 1 }
    }
  }
}

main is {
  _ -> {
    println(unwrap_or(Some(77) 10))
    println(unwrap_or(None 99))
    println(unwrap_res(Ok(123)))
    println(unwrap_res(Err("fail")))
  }
}
"""

_LAKE_CTRL_4 = """\
-- Value-matched branches, self() transitions, b"..." and char literals
+std.io.{ println }

sum_to is {
  n i64.0 acc i64 -> ret i64 {
    ret acc
  }
  n i64 acc i64 -> ret i64 {
    ret self(n - 1 acc + n)
  }
}

classify is {
  x i64 -> ret str {
    when x == 'A' {
      1 -> { ret b"matchA" }
      _ -> {
        when x > 65 {
          1 -> { ret "above" }
          _ -> { ret "below" }
        }
      }
    }
  }
}

main is {
  _ -> {
    println(sum_to(10 0))
    println(classify(65))
    println(classify(70))
    println(classify(40))
  }
}
"""


SPECS = {
    'lake87041': (
        'lake-native-compiler',
        'Lake process-oriented systems language (machines, @rt, +std.io, pid/wait message passing, self(), records, generic enums, when) / CPython WASI',
        'https://github.com/morphqdd/lake-native-compiler',
        [
            (_LAKE_CTRL_1, 'task 0\ntask 1\ngot=42\n'),
            (_LAKE_CTRL_2, 'ok:lake:3\n10\n46\n2\n'),
            (_LAKE_CTRL_3, '77\n99\n123\n-1\n'),
            (_LAKE_CTRL_4, '55\nmatchA\nabove\nbelow\n'),
        ],
        [
            '+std.io.{ println }\nworker is { _ -> { println("no main") } }\n',
            '+std.io.{ println }\nmain is { _ -> { println("unclosed") }\n',
            'main is { _ -> { println("missing import") } }\n',
            '+std.io.{ println }\nmain is { _ -> { when 5 { 1 -> { println("one") } } } }\n',
            '+std.io.{ println }\nf is { n i64 -> ret i64 { ret n } }\nmain is { _ -> { println(f("wrong")) } }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87041a.py', k], tests, ref)
