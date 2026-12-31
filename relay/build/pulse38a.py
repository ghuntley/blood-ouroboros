import json
def adv(s):
    escape={34:'\\"',92:'\\\\',10:'\\n',9:'\\t',32:'\\ '}
    return '(adventure output 1)\n(init (print "'+s.translate(escape)+'") (exit))\n'
def mathprog(s):
    return ''.join("printf '%s\\n', '"+line.replace("'","''")+"';\n" for line in s[:-1].split('\n'))+'end;\n'
def coffee(s):
    assert s.endswith('\n')
    return 'main(doc,op){\n'+''.join('println('+json.dumps(x,ensure_ascii=False)+');\n' for x in s[:-1].split('\n'))+'}\n'
def hover(s):
    assert '\0' not in s and '\\n' not in s and '\\t' not in s and '\\b' not in s and '\\0' not in s
    return '^0 <= '+json.dumps(s,ensure_ascii=False)+'\n<= lib:io/puts\n'
wrap={'advsys':adv,'mathprog':mathprog,'coffeec4d':coffee,'hoverfly':hover}
labels={'advsys':['ADVSYS','Adventure definition and INIT handler subset / CPython WASI'],
        'mathprog':['Mathprog','GNU MathProg parameters, arithmetic and indexed printf / CPython WASI'],
        'coffeec4d':['COFFEE Cinema 4D','C.O.F.F.E.E. scalar console and main subset / CPython WASI'],
        'hoverfly':['Hoverfly','Hoverfly integer, object and stream subset / CPython WASI']}
def register(reg):
    rows=[
    ('advsys','www.ifarchive.org/if-archive/programming/advsys/advsys.ansi.tar.Z',[
        ('(define (f n) (if (< n 2) 1 (* n (f (- n 1))))) (init (print-number (f 5)))','120'),
        ('(variable n) (init (setq n 3) (while (> n 0) (print-number n) (setq n (- n 1))) (terpri))','321\n'),
        ('(init (print "a   b")(exit)(print "c"))','a b')]),
    ('mathprog','rosettacode.org/wiki/Category:Mathprog',[
        ("param n := 3; printf {i in 1..n}: '%d ', i^2; end;",'1 4 9 '),
        ("param k := 6; printf '%d', k * 7; end;",'42'),
        ("param w symbolic := 'I''m'; printf '%s', w; end;","I'm")]),
    ('coffeec4d','developers.maxon.net/forum/topic/4126/3666_dynamics',[
        ('var a=5+3; var b=4; println(a/b);','2.0\n'),
        ('main(doc,op) {var i=3; i *= 7; println(i + 4);}','25\n'),
        ('var a="rain"; println(a+"bow");','rainbow\n')]),
    ('hoverfly','github.com/gXLg/hoverfly-eso/tree/e2dbc5a11acb841b601c37e22257e9e49148bd6c',[
        ('#1 <= 13 * 5\n&1 <= #1\n&1 <= #1 + 1','AB'),
        ('^1 <= "Cat"\n#1 <= 1\n#2 <= ^1 => #1\n&1 <= #2','a'),
        ('#1 <= 1\n#0 <= #0 + #1\n&1 <= 88\n&1 <= 89','Y')])]
    for name,ref,tests in rows:
        s='Hello "world"!\n'
        reg(name,'python',['-B','/tools/pulse38a/'+name+'.py'],tests+[(wrap[name](s),s)],ref)
