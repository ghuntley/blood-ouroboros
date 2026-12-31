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


def _escape_richtea_str(s):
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
        elif c in '{}':
            out.append('\\x%02x' % o)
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


def emit_capy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('capy wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'core :: #mod("core");\n\n'
        'main :: () -> i32 {\n'
        '    core.println("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'capy88030')


def emit_richtea(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'Import("*" from:"modules/std")\n'
        'Print("' + _escape_richtea_str(left) + D + _escape_richtea_str(right) + '" appendNewLine:false)\n'
    )
    return _make_source(raw, prog, 'richtea88030')


wrap = {
    'capy88030': emit_capy,
    'richtea88030': emit_richtea,
}


# --- Positive controls & negative checks ---

_CAPY_CTRL_1 = """\
// Bindings, shadowing, pointers, casts, and structs
core :: #mod("core");

Person :: struct {
    name: str,
    age: i32,
};

main :: () -> i32 {
    foo := true;
    core.println(foo);
    foo :: 5;
    core.println(foo);

    x := 10;
    px := ^mut x;
    px^ = 42;
    ch := char.(65);

    gandalf := Person.{
        name = "Gandalf",
        age = 2000,
    };
    gandalf.age += 1;
    core.println(gandalf.name, ":", gandalf.age, ":", x, ":", ch);
    0
}
"""

_CAPY_CTRL_2 = """\
// Sum types: enums with payload, switch, optionals, and error unions with .try
core :: #mod("core");

Web_Event :: enum {
    Page_Load,
    Key_Press: char,
    Click: struct {
        x: i64,
        y: i64,
    },
};

Custom_Error :: enum {
    Input_Too_Big,
    Bad_Input,
};

try_to_double :: (num: u64) -> Custom_Error!u64 {
    if num == 5 {
        return Custom_Error.Bad_Input;
    }
    if num > 10 {
        return Custom_Error.Input_Too_Big;
    }
    num * 2
}

pipe_work :: (n: u64) -> Custom_Error!u64 {
    v := try_to_double(n).try;
    v + 1
}

main :: () -> i32 {
    ev : Web_Event = Web_Event.Click.{ x = 20, y = 80 };
    switch e in ev {
        .Page_Load => core.println("load"),
        .Key_Press => core.println("key=", e),
        .Click => core.println("click=", e.x, ",", e.y),
    }

    msg : ?str = "ok";
    if #is_variant(msg, str) {
        core.println("opt=", #unwrap(msg));
    }

    switch r in pipe_work(4) {
        u64 => core.println("ok=", r),
        Custom_Error => core.println("err"),
    }
    switch r2 in pipe_work(5) {
        u64 => core.println("ok=", r2),
        Custom_Error => core.println("err2"),
    }
    0
}
"""

_CAPY_CTRL_3 = """\
// Comptime execution, labeled break, defer LIFO order, and recursion
core :: #mod("core");
math :: #mod("core").math;

powers := comptime {
    arr : [3]i32;
    arr[0] = math.pow_i32(2, 1);
    arr[1] = math.pow_i32(2, 2);
    arr[2] = math.pow_i32(2, 3);
    arr
};

fib :: (n: i32) -> i32 {
    if n <= 1 {
        return n;
    }
    fib(n - 1) + fib(n - 2)
}

run_defer :: () {
    defer core.println("second");
    defer core.println("first");
    core.println("body");
}

main :: () -> i32 {
    picked := `calc: {
        if 2 < 5 {
            break `calc 42;
        }
        5
    };
    core.println("pow=", powers[0], ",", powers[1], ",", powers[2], " calc=", picked, " fib=", fib(7));
    run_defer();
    0
}
"""

_CAPY_CTRL_4 = """\
// First-class functions, arrays/slices, distinct types, and reflection
core :: #mod("core");
meta :: #mod("core").meta;

Seconds :: distinct i32;

apply :: (f: (a: i32, b: i32) -> i32, x: i32, y: i32) -> i32 {
    f(x, y)
}

main :: () -> i32 {
    s : Seconds = 15;
    res := apply((a: i32, b: i32) -> i32 { a * 10 + b }, 3, 7);
    nums := i32.[4, 8, 15];
    slice : []i32 = nums;
    slice[1] = 16;

    info_arr := [3]i32;
    switch info in meta.get_type_info(info_arr) {
        .Array => {
            core.assert(info.len == 3);
            core.assert(info.sub_ty == i32);
        }
        _ => {}
    }

    core.println("s=", s, " res=", res, " nums=", nums[0], ",", nums[1], ",", nums[2]);
    0
}
"""

_RICHTEA_CTRL_1 = """\
// Variables, arithmetic, ternary, string interpolation, and Print attributes
Import("*" from:"modules/std")

Let(a:10 b:3 name:"RichTea")
Set(attribute:name to:"Alice")
Increment(attribute:a by:2)
Print("Hi { name }: { a + b } { a - b } { a * b } { a % b }" appendNewLine:true)
Let(grade:(a >= 12 ? "pass" : "fail"))
Print("grade={ grade }" appendNewLine:false)
Print("!" prependNewLine:false)
"""

_RICHTEA_CTRL_2 = """\
// Conditionals: If/else and Switch
Import("*" from:"modules/std")

Let(score:75 day:"Friday")
If(score >= 60 :{
  Print("Pass!")
} :else{
  Print("Fail.")
})

Switch(value:day
  :Monday{ Print("Mon") }
  :Friday{ Print("TGIF") }
  :default{ Print("Other") }
)
"""

_RICHTEA_CTRL_3 = """\
// Loops: For, While, ForEach, and Map with _
Import("*" from:"modules/std")

For(3 as:"i" :{
  Print("i={ i } " appendNewLine:false)
})
Print("")

Let(count:0)
While(condition:count < 3 :{
  Print("w={ count } " appendNewLine:false)
  Increment(attribute:count by:1)
})
Print("")

Let(numbers:[1, 2, 3])
Map(input:numbers :mapFunction{
  Return(_ * 2)
})
ForEach(in:_ as:"n" :{
  Print("{ n }" appendNewLine:false)
})
Print("")
"""

_RICHTEA_CTRL_4 = """\
// First-class node references, anonymous scopes, Return, and string methods
Import("*" from:"modules/std")

(:{
  Let(temp:42)
  Return(temp)
})
Print("scope={ _ }")

Let(adder:@(x:0 y:0 :{
  Return(x + y)
}))
adder(x:19 y:23)
Print("sum={ _ }")

Let(words:["hello", "tea"])
Map(input:words :mapFunction{
  Return(_.toUpperCase())
})
ForEach(in:_ as:"w" :{
  Print(w)
})
"""


SPECS = {
    'capy88030': (
        'capy',
        'Capy statically-typed compiled language (::/ :=, casts, [N]T/[]T, ^T/^mut T, struct, distinct, enum payloads, ?T/E!T, switch, labeled break/defer, comptime, meta, core.println) / CPython WASI',
        'https://github.com/capy-language/capy',
        [
            (_CAPY_CTRL_1, 'true\n5\nGandalf:2001:42:A\n'),
            (_CAPY_CTRL_2, 'click=20,80\nopt=ok\nok=9\nerr2\n'),
            (_CAPY_CTRL_3, 'pow=2,4,8 calc=42 fib=13\nbody\nfirst\nsecond\n'),
            (_CAPY_CTRL_4, 's=15 res=37 nums=4,16,15\n'),
        ],
        [
            'core :: #mod("core");\nmain :: () -> bool { true }\n',
            'core :: #mod("core");\nmain :: () -> i32 { x :: 1; x = 2; 0 }\n',
            'core :: #mod("core");\nmain :: () -> i32 { core.println("unterminated); 0 }\n',
            'core :: #mod("core");\nhelper :: () -> i32 { 0 }\n',
        ],
    ),
    'richtea88030': (
        'RichTea',
        'RichTea attribute/branch function-call language (Import std, Let/Set/Increment, { expr } interpolation, If/Switch/For/While/ForEach/Map, _, @Fn refs, scopes/Return, Print) / CPython WASI',
        'https://github.com/RichTeaLang/RichTea',
        [
            (_RICHTEA_CTRL_1, 'Hi Alice: 15 9 36 0\ngrade=pass!\n'),
            (_RICHTEA_CTRL_2, 'Pass!\nTGIF\n'),
            (_RICHTEA_CTRL_3, 'i=0 i=1 i=2 \nw=0 w=1 w=2 \n246\n'),
            (_RICHTEA_CTRL_4, 'scope=42\nsum=42\nHELLO\nTEA\n'),
        ],
        [
            'Print("missing std import")\n',
            'Import("*" from:"modules/std")\nPrint("unterminated)\n',
            'Import("*" from:"modules/std")\nPrint(undefined_var)\n',
            'Import("*" from:"modules/std")\nPrint("{ 1 / 0 }")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88030a.py', k], tests, ref)
