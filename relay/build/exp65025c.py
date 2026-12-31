import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "objj65025": [
        "Objective-J",
        "Cappuccino Objective-C-style JS superset: @implementation, categories, [obj msg:arg], @selector / QuickJS",
    ]
}


def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'CPLog("{_esc(left)}{D}{_esc(right)}");\n'
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="objj65025"):
    return d


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {"objj65025": emit}

tests = [
    (
        "@implementation Counter : CPObject {\n  int _val;\n}\n- (id)initWithStart:(int)v {\n  self = [super init];\n  if (self) { _val = v; }\n  return self;\n}\n- (int)add:(int)a times:(int)b {\n  _val += a * b;\n  return _val;\n}\n@end\nvar c = [[Counter alloc] initWithStart:2];\nCPLog([c add:5 times:8]);\n",
        "42",
    ),
    (
        '@implementation Greeter : CPObject {}\n- (CPString)greet:(CPString)who { return "Hello, " + who; }\n@end\n@implementation Greeter (Loud)\n- (CPString)shout:(CPString)who { return [[self greet:who] toUpperCase]; }\n@end\nvar g = [[Greeter alloc] init];\nvar sel = @selector(shout:);\nCPLog([g respondsToSelector:sel] + ":" + [g performSelector:sel withObject:"objj"]);\n',
        "true:HELLO, OBJJ",
    ),
    (
        '@implementation Box : CPObject { int _x; }\n- (void)setX:(int)v { _x = v; }\n- (int)x { return _x; }\n@end\nvar b = [[Box alloc] init];\n[b setX:7];\nCPLog([b className] + "=" + [b x]);\n',
        "Box=7",
    ),
]

bad = {
    "objj65025": [
        "var o = [[CPObject alloc] init]; [o missingSelector];\n",
        "@implementation Broken : CPObject\n",
        "@implementation Sub : MissingSuper {} @end\n",
    ]
}


def register(reg):
    reg(
        "objj65025",
        "qjs",
        ["--std", "--script", "/tools/exp65025c_objj65025.js"],
        tests,
        "en.wikipedia.org/wiki/Objective-J",
    )
