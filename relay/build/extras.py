def register(reg):
    def js(n, a, b, url):
        reg(n, "qjs", ["--std", "--script", "/tools/" + n + ".js"], [a, b], url)

    js(
        "coffee",
        ("twice = (x) -> x*2\nprint twice 21", "42\n"),
        ('print [1..3].join("")', "123\n"),
        "coffeescript.org/",
    )
    js(
        "live",
        ("twice = (x) -> x*2\nprint twice 21", "42\n"),
        ("print 2 ** 3", "8\n"),
        "livescript.net/",
    )
    js(
        "scheme",
        ("(display (* 6 7))", "42"),
        ("(display (car (list 3 4)))", "3"),
        "www.biwascheme.org/",
    )
    js(
        "ts",
        ("enum E {A=42};print(E.A)", "42\n"),
        ("function f(x:number):number{return x*2} print(f(3))", "6\n"),
        "www.typescriptlang.org/",
    )
    js(
        "civet",
        ("n := 6\nprint(n*7)", "42\n"),
        ("x := [1,2]\nprint(x.length)", "2\n"),
        "civet.dev/",
    )
    js(
        "cljs",
        ("(js/print (* 6 7))", "42\n"),
        ("(let [a 2] (js/print (+ a 3)))", "5\n"),
        "clojurescript.org/",
    )
    js("jsonata", ("6*7", "42"), ('$uppercase("abc")', "ABC"), "jsonata.org/")
    js("jmespath", ("sum(`[1,2,3]`)", "6"), ("reverse('abc')", "cba"), "jmespath.org/")
    js(
        "jsonlogic",
        ('{"*":[6,7]}', "42"),
        ('{"cat":["a","b"]}', "ab"),
        "jsonlogic.com/",
    )
    reg(
        "c",
        "clang",
        [],
        [
            ('#include <stdio.h>\nint main(){printf("%d",6*7);}', "42"),
            (
                "#include <stdio.h>\nint main(){for(int i=0;i<3;i++)putchar(65+i);}",
                "ABC",
            ),
        ],
        "en.cppreference.com/w/c/",
    )
    reg(
        "cpp",
        "clang",
        [],
        [
            (
                '#include <cstdio>\ntemplate<int N>int f(){return N*7;}int main(){std::printf("%d",f<6>());}',
                "42",
            ),
            (
                '#include <cstdio>\nint main(){auto f=[](int i){return i+1;};std::printf("%d",f(3));}',
                "4",
            ),
        ],
        "isocpp.org/",
    )
    reg(
        "fennel",
        "lua",
        ["/tools/fnl.lua"],
        [("(print (* 6 7))", "42\n"), ("(let [x 9] (print (+ x 1)))", "10\n")],
        "fennel-lang.org/",
    )
    reg(
        "boolfuck",
        "boolfast",
        [],
        [("+;+;;;;;+;+;", "A"), (">+[<+>+]<;+;+;+;;;;", "\x05")],
        "esolangs.org/wiki/Boolfuck",
    )
    reg(
        "befunge",
        "python",
        ["/tools/funge.py"],
        [("67*.@", "42 "), (">1v\n  >2+.@", "3 ")],
        "github.com/catseye/Funge-98",
    )
    reg(
        "fish",
        "python",
        ["/tools/fish.py"],
        [("67*n;", "42"), ('"ba"oo;', "ab")],
        "esolangs.org/wiki/Fish",
    )

    def go(n, a, b, url):
        reg(n, "morego", [n], [a, b], url)

    go(
        "go",
        ("package main\nfunc main(){print(6*7)}", "42"),
        ("package main\nfunc main(){for i:=0;i<3;i++{print(i)}}", "012"),
        "go.dev/ref/spec",
    )
    go("anko", ("a=7; a*6", "42"), ("len([3,4,5])", "3"), "github.com/mattn/anko")
    go("risor", ("6*7", "42"), ("len([1,2])", "2"), "risor.io/")
    go("ivy", ("6*7", "42\n"), ("+/1 2 3", "6\n"), "pkg.go.dev/robpike.io/ivy")
    go("cel", ("6*7", "42"), ("size([1,2])", "2"), "cel.dev/")
    go("jsonnet", ("local x=6; x*7", "42"), ("std.length([1,2])", "2"), "jsonnet.org/")

    def rb(n, a, b, url):
        reg(n, "ruby", ["--disable-gems", "/tools/" + n + ".rb"], [a, b], url)

    reg("ante", "antefast", [], [("8♦8♥3♦2♠J♦", "A"), ("9♦8♥J♦", "H"), ("4♦Q♦10♦A♦2♠K♦","42")], "github.com/michaeldv/ante")
    reg(
        "aheui", "aheuifast", [], [
        ("박반다망하", "4\n"),
        ("밤밝따망하", "28\n")],
        "aheui.readthedocs.io/en/latest/specs.en.html",
    )
    rb(
        "golfscript",
        ("6 7*", "42\n"),
        ("'ab' 2*", "abab\n"),
        "www.golfscript.com/golfscript/",
    )
    reg(
        "lolcode",
        "lol",
        [],
        [
            ("HAI 1.2\nVISIBLE SUM OF 5 AN 6\nKTHXBYE\n", "11\n"),
            ('HAI 1.2\nI HAS A X ITZ "hi"\nVISIBLE X!\nKTHXBYE\n', "hi"),
        ],
        "github.com/justinmeza/lolcode-spec",
    )
    js("k", ("6*7", "42"), ("+/1 2 3", "6"), "github.com/JohnEarnest/ok")
    js("bqn", ("6×7", "42"), ("+´1‿2‿3", "6"), "mlochbaum.github.io/BQN/")
    js("lil", ("6*7", "42"), ("sum 1,2,3", "6"), "internet-janitor.itch.io/decker")
    reg(
        "janet",
        "janet",
        [],
        [("(print (* 6 7))", "42\n"), ("(print (length [1 2 3]))", "3\n")],
        "janet-lang.org/",
    )
    reg(
        "hy",
        "python",
        ["-B", "/tools/hylang.py"],
        [("(print (* 6 7))", "42\n"), ("(print (len [1 2]))", "2\n")],
        "hylang.org/",
    )
    reg(
        "pip",
        "python",
        ["-B", "/tools/pip/main.py"],
        [("6*7", "42\n"), ("3+9", "12\n")],
        "dloscutoff.github.io/pip/",
    )
    reg(
        "pyth",
        "python",
        ["-B", "/tools/pyth/main.py"],
        [("*6 7", "42\n"), ('+"a""b"', "ab\n")],
        "github.com/isaacg1/pyth",
    )
    js("forth", ("6 7 * . ", " 42"), ("65 emit 66 emit ", "AB"), "forth-standard.org/")
    reg(
        "lox",
        "lox",
        [],
        [("print 6*7;", "42\n"), ("fun f(x){return x+1;}print f(3);", "4\n")],
        "craftinginterpreters.com/",
    )
    reg(
        "pocket",
        "pocket",
        [],
        [("print(6*7)", "42\n"), ("print([1,2,3].length)", "3\n")],
        "github.com/ThakeeNathees/pocketlang",
    )
    reg(
        "berry",
        "berry",
        [],
        [("print(6*7)", "42\n"), ("print(size([1,2,3]))", "3\n")],
        "github.com/berry-lang/berry",
    )
    reg(
        "gravity",
        "gravity",
        [],
        [
            ("func main(){System.print(6*7);}", "42\n"),
            ("func main(){var x=3;System.print(x+1);}", "4\n"),
        ],
        "github.com/marcobambini/gravity",
    )
    reg(
        "postscript",
        "python",
        ["/tools/postscript.py"],
        [
            ("/square {dup mul} def 7 square =", "49\n"),
            ("3 {(ha) print} repeat", "hahaha"),
        ],
        "www.adobe.com/jp/print/postscript/pdfs/PLRM.pdf",
    )
    reg(
        "dc",
        "python",
        ["/tools/dc.py"],
        [("6 7*p", "42\n"), ("[d*]sa 5 lax n", "25")],
        "www.gnu.org/software/bc/manual/dc-1.05/html_mono/dc.html",
    )
    js("lits", ("6 * 7", "42"), ("let a = 3; a + 1", "4"), "github.com/mojir/lits")
    js(
        "pointfree",
        ("6 7 *", "42"),
        ("3 dup +", "6"),
        "github.com/thi-ng/umbrella/tree/develop/packages/pointfree-lang",
    )
    js(
        "feel",
        ("6*7", "42"),
        ("sum([1,2,3])", "6"),
        "docs.camunda.io/docs/components/modeler/feel/what-is-feel/",
    )
    js(
        "xquery",
        ("let $x := 6 return $x*7", "42"),
        ('upper-case("abc")', "ABC"),
        "www.w3.org/TR/xquery-31/",
    )
    js(
        "mathjs",
        ("6*7", "42"),
        ("sum([1,2,3])", "6"),
        "mathjs.org/docs/expressions/syntax.html",
    )
    js(
        "logo",
        ("print product 6 7", "42\n"),
        ('repeat 3 [type "hi]', "hihihi"),
        "github.com/inexorabletash/jslogo",
    )
    js(
        "liquid",
        ("{% for x in (1..3) %}{{ x }}{% endfor %}", "123"),
        ('{{ "abc" | upcase }}', "ABC"),
        "shopify.github.io/liquid/",
    )
    js(
        "handlebars",
        ("{{#if true}}yes{{/if}}", "yes"),
        ('{{#with "abc"}}{{this}}{{/with}}', "abc"),
        "handlebarsjs.com/",
    )
    js(
        "nunjucks",
        ("{% for a in [1,2] %}{{a}}{% endfor %}", "12"),
        ('{{ "abc" | upper }}', "ABC"),
        "mozilla.github.io/nunjucks/",
    )
    from ppm import piet

    reg(
        "piet",
        "piet",
        ["-cs", "1", "-"],
        [("hex:" + piet(s.encode()).hex(), s) for s in ["A", "ok!"]],
        "www.dangermouse.net/esoteric/piet.html",
    )

    def rust(n, a, b, url):
        reg(n, "rustvm", [n], [a, b], url)

    rust("rhai", ("6*7", "42"), ("let a=[3,4]; a.len", "2"), "rhai.rs/")
    rust("ketos", ("(* 6 7)", "42"), ("(+ 2 3 4)", "9"), "github.com/murarth/ketos")
    rust("koto", ("6*7", "42"), ("x = 3\nx + 1", "4"), "koto.dev/")
    rust(
        "wlambda",
        ("6 * 7", "42"),
        ("!x = 4; x + 2", "6"),
        "github.com/WeirdConstructor/WLambda",
    )
    rust(
        "dyon",
        ("fn main() { println(6*7) }", "42\n"),
        ("fn main() { x := 3\nprintln(x+1)\n}", "4\n"),
        "github.com/PistonDevelopers/dyon",
    )
