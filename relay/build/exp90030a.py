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


def _escape_grenat_double(s, escape_trailing_hash=False):
    out = []
    n = len(s)
    for i, c in enumerate(s):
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
        elif c == '#' and ((i + 1 < n and s[i + 1] == '{') or (escape_trailing_hash and i + 1 == n)):
            out.append('\\#')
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


def emit_grenat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('grenat wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'def main\n'
        '  puts "'
        + _escape_grenat_double(left, escape_trailing_hash=True)
        + D
        + _escape_grenat_double(right, escape_trailing_hash=False)
        + '"\nend\n'
    )
    return _make_source(raw, prog, 'grenat90030')


wrap = {
    'grenat90030': emit_grenat,
}


_GRENAT_CTRL_1 = """\
# Typed structs, taint checking (~T / check / ?), and string interpolation
struct Summary
  title: String           ## 8 words at most
  bullets: Array(String)  ## 3 to 5 key points
end

def summarize(article: String) -> ~Summary uses llm
  Summary(title: "Grenat Report", bullets: ["typed", "taint-checked", "agentic", article[0, 6]])
end

def headline(article: String) -> String uses llm
  summarize(article).check { |s| s.bullets.size.between?(3, 5) }?.title
end

def main uses llm
  s = summarize("agents in production").check { |r| r.bullets.size == 4 }?
  puts "#{headline("hello world")}: #{s.bullets.join(" | ")}"
end
"""

_GRENAT_CTRL_2 = """\
# Array set operators, slicing, flatten, each_slice, reduce, transform_values, then
def main
  a = [1, 2, 3, 4]
  b = [3, 4, 5, 6]
  inter = a & b
  uni = a | b
  diff = a - b
  word = "grenat"
  nested = [[1, 2], [3, 4]].flatten
  pairs = nested.each_slice(2).map { |p| p.reduce(:+) }
  counts = {ok: 2, fail: 1}.transform_values { |v| v * 10 }.then { |h| "#{h[:ok]}/#{h[:fail]}" }
  puts "#{inter.join(",")};#{uni.size};#{diff.join(",")}"
  puts "#{word[0, 4]}:#{word[1..]}"
  puts "#{pairs.join("+")}=#{pairs.reduce(:+)} #{counts}"
end
"""

_GRENAT_CTRL_3 = """\
# Recursive def, if/elsif/else, while, blocks, safe navigation (?.)
def fib(n: Int) -> Int
  if n < 2
    n
  elsif n == 2
    1
  else
    fib(n - 1) + fib(n - 2)
  end
end

def main
  nums = []
  i = 1
  while i <= 6
    nums << fib(i)
    i = i + 1
  end
  evens = nums.select { |x| x % 2 == 0 }
  empty_list = []
  first_up = ["alpha", "beta"].first?.upcase
  none_up = empty_list.first?.upcase
  puts "fibs=#{nums.join(",")} evens=#{evens.join(",")}"
  puts "first=#{first_up} none=#{none_up}"
end
"""

_GRENAT_CTRL_4 = """\
# Secret values, trust!, hashes, format, and assert_equal
def fetch_payload -> ~String
  "verified-body"
end

def main uses env
  tok = Credentials.fetch(:github, :token)
  body = fetch_payload().trust!
  headers = {"Accept" => "application/json", "X-Mode" => "safe"}
  assert_equal("safe", headers["X-Mode"])
  msg = format("%s:%d", body, headers.size)
  puts msg
  # Secret tok is held safely without printing or interpolating
  ok = tok != nil
  puts "secret_present=#{ok}"
end
"""


SPECS = {
    'grenat90030': (
        'grenat',
        'Grenat AI-agent language (def main, typed defs/uses, struct, ~T taint check/trust!, Secret protection, array set ops/slicing, blocks, puts) / CPython WASI',
        'https://github.com/itsmedit/grenat',
        [
            (_GRENAT_CTRL_1, 'Grenat Report: typed | taint-checked | agentic | agents\n'),
            (_GRENAT_CTRL_2, '3,4;6;1,2\ngren:renat\n3+7=10 20/10\n'),
            (_GRENAT_CTRL_3, 'fibs=1,1,2,3,5,8 evens=2,8\nfirst=ALPHA none=\n'),
            (_GRENAT_CTRL_4, 'verified-body:2\nsecret_present=true\n'),
        ],
        [
            'def main\n  raw = untrusted("unvalidated")\n  puts raw\nend\n',
            'def main uses env\n  tok = Credentials.fetch(:tracker, :token)\n  puts "Bearer #{tok}"\nend\n',
            'def main\n  s = untrusted("short").check { |x| x.size > 20 }?\n  puts s\nend\n',
            'def main\n  puts undefined_symbol\nend\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp90030a.py', k], tests, ref)
