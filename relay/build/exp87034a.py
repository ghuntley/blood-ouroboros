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


def _escape_cb_str(s):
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


def emit_comeback(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'package main\n'
        'func main() {\n'
        'print("' + _escape_cb_str(left) + D + _escape_cb_str(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'comeback87034')


wrap = {
    'comeback87034': emit_comeback,
}


# --- Positive controls & negative checks ---

_CB_CTRL_1 = """\
package main

type Counter struct {
	counts map[string]int
	total  int
}

// An inout receiver is the value the method was called on.
func (c inout Counter) Add(word string) {
	c.counts[word]++
	c.total++
}

func main() {
	c := Counter{counts: map[string]int{}}
	for _, w := range []string{"to", "be", "or", "not", "to", "be"} {
		c.Add(w)
	}
	for word, n := range c.counts {
		println(word, n)
	}
	println("words:", c.total)
}
"""

_CB_CTRL_2 = """\
package main

func fact(n int) int {
	if n <= 1 {
		return 1
	}
	return n * fact(n-1)
}

func bump(x inout int, delta int) {
	x += delta
}

func makeAdder(base int) func(int) int {
	return func(k int) int {
		return base + k
	}
}

func main() {
	v := 10
	bump(&v, 5)
	add3 := makeAdder(3)
	tag := "none"
	switch v {
	case 15:
		tag = "fifteen"
	default:
		tag = "other"
	}
	println("fact=", fact(6), "v=", v, "add=", add3(9), "tag=", tag)
}
"""

_CB_CTRL_3 = """\
package main

func worker(ch chan int, base int) {
	sum := 0
	for i := 1; i <= 4; i++ {
		sum += base + i
	}
	ch <- sum
}

func emitDeferred() {
	defer println("defer:first")
	defer println("defer:second")
	print("body ")
}

func main() {
	ch := make(chan int, 1)
	go worker(ch, 10)
	res := <-ch
	xs := []int{3, 1, 4}
	xs = append(xs, 9)
	swap(xs, 0, 2)
	last := pop(xs)
	emitDeferred()
	println("ch=", res, "last=", last, "len=", len(xs))
}
"""

_CB_CTRL_4 = """\
package main

/* Multi-line comment
   testing valid borrow lifetime + map ops + raw string */
func main() {
	nums := []int{7, 8, 9}
	first := &nums[0]
	println("first=", *first)
	nums = append(nums, 10)
	m := map[string]int{"a": 1, "b": 2}
	delete(m, "a")
	println(`raw:ok`, "len=", len(nums), "b=", m["b"])
}
"""


SPECS = {
    'comeback87034': (
        'comeback',
        'comeback memory-safe Go-syntax systems language (package/func/struct/inout/borrow-check/for-range/switch/defer/go-chan/print) / CPython WASI',
        'https://github.com/comeback-lang/comeback',
        [
            (_CB_CTRL_1, 'to 2\nbe 2\nor 1\nnot 1\nwords: 6\n'),
            (_CB_CTRL_2, 'fact= 720 v= 15 add= 12 tag= fifteen\n'),
            (_CB_CTRL_3, 'body defer:second\ndefer:first\nch= 50 last= 9 len= 3\n'),
            (_CB_CTRL_4, 'first= 7\nraw:ok len= 4 b= 2\n'),
        ],
        [
            (
                'package main\n'
                'func main() {\n'
                '    nums := []int{1, 2, 3}\n'
                '    first := &nums[0]\n'
                '    nums = append(nums, 4)\n'
                '    println(first)\n'
                '}\n'
            ),
            'package helper\nfunc main() {\n    println("wrong package")\n}\n',
            'package main\nfunc main() {\n    println(undefinedSymbol)\n}\n',
            'package main\nfunc main() {\n    print("unterminated)\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87034a.py', k], tests, ref)
