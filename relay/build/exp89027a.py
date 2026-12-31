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
        elif c == '\a':
            out.append('\\a')
        elif c == '\b':
            out.append('\\b')
        elif c == '\f':
            out.append('\\f')
        elif c == '\v':
            out.append('\\v')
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


def emit_hike(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'package main\n'
        'func printf(format string, ...) int\n'
        'func main() int {\n'
        '    printf("%s", "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'hike89027')


wrap = {
    'hike89027': emit_hike,
}


_HIKE_CTRL_1 = """\
package main

func printf(format string, ...) int
func puts(str string) int

type Point struct { X, Y float64 }

func Divide(a, b int) (int, bool) {
    if b == 0 {
        return 0, false
    }
    return a / b, true
}

func main() int {
    pt := Point{X: 1.5, Y: 2.5}
    vals := []int{10, 20, 30}
    total := 0
    for idx, v := range vals {
        total = total + idx + v
    }
    q, ok := Divide(42, 6)
    _, bad := Divide(10, 0)
    puts("hike-ctrl-1")
    printf("pt=(%.1f,%.1f) total=%d q=%d ok=%d bad=%d\\n", pt.X, pt.Y, total, q, ok, bad)
    return 0
}
"""

_HIKE_CTRL_2 = """\
package main

func printf(format string, ...) int

func makeAdder(base int) func(int) int {
    return func(n int) int {
        return base + n
    }
}

func ExtractTail(input []byte) []byte {
    var result []byte
    area(64) {
        working := make([]byte, 16)
        copy(working, input)
        tail := working[len(working)-4:]
        result = deepcopy(tail)
    }
    return result
}

func main() int {
    add100 := makeAdder(100)
    counter := 0
    inc := func() int {
        counter = counter + 1
        return counter
    }
    inc()
    inc()
    task := Async(func() int {
        return 40 + 2
    })
    buf := []byte{65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 87, 88, 89, 90}
    tail := ExtractTail(buf)
    printf("add=%d cnt=%d task=%d tail=%s\\n", add100(42), inc(), <-task, string(tail))
    return 0
}
"""

_HIKE_CTRL_3 = """\
package main

import (
    "std/slices"
)

func printf(format string, ...) int

func Add[T int | float64](a T, b T) T {
    return a + b
}

func main() int {
    nums := []int{5, 2, 8, 1, 9, 4}
    evens := slices.Filter[int](nums, func(x int) bool {
        return x % 2 == 0
    })
    mapped := slices.Map[int, int](evens, func(x int) int {
        return x * 10
    })
    val, ok := slices.Find[int](nums, func(x int) bool {
        return x > 5
    })
    idx := slices.IndexFunc[int](nums, func(x int) bool {
        return x > 5
    })
    slices.SortBy[int](nums, func(a int, b int) bool {
        return a > b
    })
    printf("add=%d mapped0=%d find=%d(%d)@%d top=%d\\n", Add[int](7, 8), mapped[0], val, ok, idx, nums[0])
    return 0
}
"""

_HIKE_CTRL_4 = """\
package main

func printf(format string, ...) int

type Entry[K, V] struct {
    Key   K
    Value V
}

type CustomDictionary[K, V] struct {
    Entries []Entry[K, V]
}

type DictIterator struct {
    Index int
}

func (d *CustomDictionary[K, V]) InitIterator(buf *byte) int {
    if buf == nil {
        return 8
    }
    it := (*DictIterator)(buf)
    it.Index = 0
    return 0
}

func (d *CustomDictionary[K, V]) Next(buf *byte) (*K, *V, bool) {
    it := (*DictIterator)(buf)
    if it.Index >= len(d.Entries) {
        return nil, nil, false
    }
    entry := &d.Entries[it.Index]
    it.Index = it.Index + 1
    return &entry.Key, &entry.Value, true
}

type Download struct {
    Blocks chan int
}

func (d *Download) InitIterator(buf *byte) int {
    return 0
}

func (d *Download) NextChannel(buf *byte) (chan int, bool) {
    return d.Blocks, true
}

func download() *Download {
    result := &Download{Blocks: make(chan int, 3)}
    Async(func() int {
        result.Blocks <- 10
        result.Blocks <- 20
        result.Blocks <- 30
        return 0
    })
    return result
}

func main() int {
    defer printf("done\\n")
    dict := &CustomDictionary[string, int]{
        Entries: []Entry[string, int]{
            Entry[string, int]{Key: "a", Value: 11},
            Entry[string, int]{Key: "b", Value: 22},
        },
    }
    dsum := 0
    for _, v := range dict {
        dsum = dsum + v
    }
    stream := download()
    csum := 0
    for block := range <-stream {
        csum = csum + block
    }
    printf("dsum=%d csum=%d\\n", dsum, csum)
    return 0
}
"""


SPECS = {
    'hike89027': (
        'hike-lang',
        'Hike systems language (Go-style structs/slices/multi-return/closures, generics, area/deepcopy, Async/chan, 2-pass iterators, direct C-ABI printf/puts) / CPython WASI',
        'https://github.com/kanryu/hike-lang',
        [
            (_HIKE_CTRL_1, 'hike-ctrl-1\npt=(1.5,2.5) total=63 q=7 ok=1 bad=0\n'),
            (_HIKE_CTRL_2, 'add=142 cnt=3 task=42 tail=WXYZ\n'),
            (_HIKE_CTRL_3, 'add=15 mapped0=20 find=8(1)@2 top=9\n'),
            (_HIKE_CTRL_4, 'dsum=33 csum=60\ndone\n'),
        ],
        [
            'package main\nfunc main() int {\n    return 1\n}\n',
            'package main\nfunc printf(format string, ...) int\nfunc main() int {\n    printf("%d\\n", undefined_sym)\n    return 0\n}\n',
            'package main\nfunc main() int {\n    x := 10 / 0\n    return x\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89027a.py', k], tests, ref)
