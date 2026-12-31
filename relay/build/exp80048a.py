import json
import re

D = "__INSERT_TABLE__"
K = "spacecase80048"


class Source(str):
    pass


def _esc_sc(s: str) -> str:
    out = []
    for seg in re.findall(r"[^\x00-\x1f\x7f\"\\ ]+|[\x00-\x1f\x7f\"\\ ]", s):
        if len(seg) == 1:
            c = seg
            o = ord(c)
            if c == "\\":
                out.append("\\\\")
            elif c == '"':
                out.append('\\"')
            elif c == " ":
                out.append("\\s")
            elif c == "\n":
                out.append("\\n")
            elif c == "\r":
                out.append("\\r")
            elif c == "\t":
                out.append("\\t")
            elif o < 32 or o == 127:
                out.append(f"\\x{o:02x}")
            else:
                out.append(c)
        else:
            out.append(seg)
    return "".join(out)


def emit_spacecase(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ["Import Stringspace;Import Stdio;Int Main(String[]Args){"]
    if left:
        parts.append('Stdio.Output("' + _esc_sc(left) + '");')
    parts.append('Stdio.Output("' + D + '");')
    if right:
        parts.append('Stdio.Output("' + _esc_sc(right) + '");')
    parts.append("Return 0;}")
    code = "".join(parts)
    res = Source(code)
    res.raw = raw
    res.k = K
    assert res.count(D) == 1 and res.isascii()
    return res


def dyn(d: str, k: str = K) -> str:
    return d


def _slot(t: str) -> str:
    m = "@@SC_SLOT@@"
    while m in t:
        m = "@" + m + "@"
    return m


def py_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    slot = _slot(s)
    body = s.replace(D, slot)
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(body) + ".replace(" + json.dumps(slot) + ", d), end='')\n"
    )


def js_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    slot = _slot(s)
    body = s.replace(D, slot)
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(body) + ".split(" + json.dumps(slot) + ").join(d));\n"
    )


POSTFIX_PROG = """\
Package Org.Esolangs.Examples.Postfix_interpreter;
Import Stdio;
Import Collections;

Public Class Postfix_interpreter {
    Const String Number_chars = "0123456789";
    Const String Math_chars = "+-*/";
    Const String Valid_chars = Number_chars + Math_chars;
    Collections.Stack<Int> Stack;
    Collections.Queue<String> Queue;

    Public Postfix_interpreter() {
        Initialize();
    }

    Public Void Initialize() {
        Stack = Collections.Stack<Int>();
        Queue = Collections.Queue<String>();
    }

    Public Int Interpret(String Input) {
        Fill_queue(Input);
        Int Output = 0;
        Try {
            Foreach (String Op In Queue) {
                Handle_op(Op);
            }
            Output = Stack.Pop();
        }
        Catch Divide_by_zero Err {
            Output = 0 - 1;
        }
        Finally {
            Initialize();
        }
        Return Output;
    }

    Private Void Fill_queue(String Input) {
        For (Int I = 0; I < Input.Length; I++) {
            Queue.Put(Input[I]);
        }
    }

    Private Void Handle_op(String Op) {
        If (Not Op In Valid_chars) {
            Return;
        } Else If (Op In Number_chars) {
            Int Num = Number_chars.Find(Op);
            Stack.Push(Num);
        } Else {
            Int Right_operand = Stack.Pop();
            Int Left_operand = Stack.Pop();
            Switch (Op) {
                Case '+': Stack.Push(Left_operand + Right_operand); Break;
                Case '-': Stack.Push(Left_operand - Right_operand); Break;
                Case '*': Stack.Push(Left_operand * Right_operand); Break;
                Case '/': Stack.Push(Left_operand / Right_operand); Break;
            }
        }
    }
}

Public Class Main {
    Public Static Int Main(String[] Args) {
        Postfix_interpreter Pfi = Postfix_interpreter();
        Int A = Pfi.Interpret("419+82/-*");
        Int B = Pfi.Interpret("34*56*+");
        Stdio.Writeln(A.To_string() + "," + B.To_string());
        Return 0;
    }
}
"""

STRIPPED_PROG = (
    "/*Whitespace-neutral\ncomment*/"
    "ImportStdio;"
    "IntFib(IntN){If(N<=1){ReturnN;}ReturnFib(N-1)+Fib(N-2);}"
    "IntMain(String[]Args){"
    "IntSum=0;IntI=1;"
    "While(I<=10){Sum+=I;I++;}"
    'Stdio.Writeln("Fib(8)="+Fib(8).To_string()+"\\sSum="+Sum.To_string());'
    "Return0;"
    "}"
)

STRINGSPACE_PROG = """\
Import Stringspace;
Import Stdio;
Int Main(String[] Args) {
    Int R = 0;
    Try {
        Int X = 10 / 0;
        R = X;
    } Catch Divide_by_zero E {
        R = 1;
    }
    If (R == 1) {
        Stdio.Writeln("caught div0 ok");
    }
    Return 0;
}
"""

SPECS = {
    K: (
        "Spacecase",
        "Whitespace-neutral Java-like language ([A-Z][a-z_]* identifiers, /* */ comments, \\s strings / Import Stringspace) / QuickJS WASI",
        "https://esolangs.org/wiki/Spacecase",
        emit_spacecase,
        [
            (POSTFIX_PROG, "24,42\n"),
            (STRIPPED_PROG, "Fib(8)=21 Sum=55\n"),
            (STRINGSPACE_PROG, "caught div0 ok\n"),
            (
                emit_spacecase('a"b\\c\nd\te f\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\te f\nZ',
            ),
        ],
        [
            "Import Stdio; Int Main(String[] Args) { int X = 1; Return 0; }",
            "Import Stdio;\n// C++ style comment is invalid\nInt Main(String[] Args) { Return 0; }",
            'Import Stdio; Int Main(String[] Args) { Stdio.Writeln("Hello World"); Return 0; }',
            "Import Stdio; Int Main(String[] Args) { Int Var2 = 5; Return 0; }",
            "Import Stdio; Int Main(String[] Args) { Int X = 1 / 0; Return 0; }",
        ],
    )
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", "/tools/exp80048a_spacecase80048.js"], tests, ref)
