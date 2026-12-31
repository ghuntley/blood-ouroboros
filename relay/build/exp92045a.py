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


def _escape_cypescript_dq(s):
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


def emit_cypescript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'print("'
        + _escape_cypescript_dq(left)
        + D
        + _escape_cypescript_dq(right)
        + '");\n'
    )
    return _make_source(raw, prog, 'cypescript92045')


wrap = {
    'cypescript92045': emit_cypescript,
}


_CYPESCRIPT_CTRL_1 = """\
// Classes, inheritance, virtual dispatch, implements, enums, and nullables
interface Measureable {
    score(): i32;
}

enum Tier {
    Base = 0,
    Silver = 10,
    Gold,
    Platinum
}

class Entity implements Measureable {
    tag: string = "entity";
    constructor(tag: string) {
        this.tag = tag;
    }
    score(): i32 {
        return 1;
    }
}

class BonusEntity extends Entity {
    mult: i32 = 1;
    constructor(tag: string, mult: i32) {
        super(tag);
        this.mult = mult;
    }
    score(): i32 {
        return 5 * this.mult;
    }
}

function findEntity(flag: boolean): Entity | null {
    if (flag) {
        return new BonusEntity("gold", Tier.Gold);
    }
    return null;
}

const items: Entity[] = [new Entity("base"), new BonusEntity("silver", 3)];
let sum: i32 = 0;
for (const it of items) {
    sum += it.score();
}

let maybe: Entity | null = findEntity(true);
let missing: Entity | null = findEntity(false);
let bonus: i32 = 0;
if (maybe != null) {
    bonus = maybe.score();
}
println(`sum=${sum}|bonus=${bonus}|null=${missing}|tiers=${Tier.Silver},${Tier.Platinum}`);
"""

_CYPESCRIPT_CTRL_2 = """\
/* Arrow functions, by-value snapshot closures, higher-order array ops, and BFS */
type Graph<T> = Map<T, T[]>;

function bfs<T>(graph: Graph<T>, start: T): T[] {
    const visited: Set<T> = new Set<T>();
    const queue: T[] = [];
    const order: T[] = [];

    visited.add(start);
    queue.push(start);

    while (queue.length > 0) {
        const node: T = queue.shift()!;
        order.push(node);
        const neighbors: T[] = graph.get(node) || [];
        for (const next of neighbors) {
            if (!visited.has(next)) {
                visited.add(next);
                queue.push(next);
            }
        }
    }
    return order;
}

let base: i32 = 100;
const snapFn = (n: i32): i32 => n + base;
base = 999; // Primitive snapshot in closure stays 100

const shared = { count: 0 };
const bump = (): void => { shared.count += 5; };
bump();
bump();

const nums: i32[] = [1, 2, 3, 4, 5, 6];
const total: i32 = nums
    .filter((n: i32): boolean => n % 2 == 0)
    .map((n: i32): i32 => n * 10)
    .reduce((acc: i32, n: i32): i32 => acc + n, 0);

const g: Graph<string> = new Map<string, string[]>();
g.set("A", ["B", "C"]);
g.set("B", ["D"]);
g.set("C", ["D", "E"]);
const order = bfs<string>(g, "A");

println(`${snapFn(7)}|${shared.count}|${total}|${JSON.stringify(order)}`);
"""

_CYPESCRIPT_CTRL_3 = """\
// Integer division, float promotion, Buffer<T>, switch fallthrough, and try/catch/finally
function risky(n: i32): i32 {
    if (n < 0) {
        throw "neg:" + n;
    }
    return n * 3;
}

let buf = new Buffer<i32>(4);
let idx: i32 = 0;
buf[idx++] = 17;
buf[idx++] = 5;
buf[idx] += 42;

let idiv: i32 = buf[0] / buf[1];
let fmix: f64 = 2 * 3.5;

let acc: string = "";
for (let k: i32 = 1; k <= 3; k++) {
    switch (k) {
        case 1:
        case 2:
            acc = acc + "L";
            break;
        default:
            acc = acc + "H";
    }
}

let trace: string = "";
try {
    trace = trace + risky(4) + ",";
    trace = trace + risky(-2);
} catch (e) {
    trace = trace + e;
} finally {
    trace = trace + "|fin";
}

println(`${idiv}|${fmix}|${buf[2]}|${acc}|${trace}`);
"""

_CYPESCRIPT_CTRL_4 = """\
// Objects, methods with this, destructuring, JSON, bitwise ops, do-while, break/continue
interface Config {
    name: string;
    port: i32;
}

const cfg: Config = { name: "cyps", port: 8080 };
const { name, port } = cfg;

let calc = {
    value: 10,
    add(x: i32): i32 {
        this.value += x;
        return this.value;
    },
    reset: function(): void {
        this.value = 0;
    }
};

let a: i32 = calc.add(5);
let b: i32 = calc.add(7);
calc.reset();

let color: i32 = (0xEF << 16) | (0x53 << 8) | 0x50;
let low: i32 = color & 0xFF;

let n: i32 = 0;
let steps: i32 = 0;
do {
    n++;
    if (n == 2) { continue; }
    if (n == 5) { break; }
    steps += n;
} while (n < 10);

let parsed = JSON.parse(JSON.stringify(cfg));
print(`${name}:${parsed.port}|${a},${b},${calc.value}|${low}|${steps}\n`);
"""


SPECS = {
    'cypescript92045': (
        'Cypescript',
        'Cypescript statically-typed native language (.csc: i32/f64/boolean/string/ptr, Buffer<T>, T[]/Map/Set, JSON, classes/extends/implements/virtual dispatch, interfaces, enums, same-repr unions, by-value snapshot closures, switch, try/catch/finally, print/println/console.log) / CPython WASI',
        'https://github.com/kr4ckhe4d/Cypescript',
        [
            (
                _CYPESCRIPT_CTRL_1,
                'sum=16|bonus=55|null=null|tiers=10,12\n',
            ),
            (
                _CYPESCRIPT_CTRL_2,
                '107|10|120|["A","B","C","D","E"]\n',
            ),
            (
                _CYPESCRIPT_CTRL_3,
                '3|7|42|LLH|12,neg:-2|fin\n',
            ),
            (
                _CYPESCRIPT_CTRL_4,
                'cyps:8080|15,22,0|80|8\n',
            ),
        ],
        [
            'const x: i32 = 1;\nx = 2;\nprintln(x);\n',
            'let x: string | i32 = "bad";\nprintln(x);\n',
            'println(missing_symbol);\n',
            'break;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
meta = labels
tools = {'cypescript92045': ['/tools/exp92045a.py', '/tools/lang_cypescript.py']}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp92045a.py', k], tests, ref)
