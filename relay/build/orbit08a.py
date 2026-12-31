import json
def program(body):
    return 'import "io.csp";\nfn main(): i32 {\n'+body+'\n    <- 0;\n}\n'
def cspydr(s):
    assert s.isascii() and '\0' not in s
    return program('    std::io::printf("%s", '+json.dumps(s)+');')
wrap={'cspydr':cspydr}
labels={'cspydr':['CSpydr','Independent CSpydr function and pipeline subset / CPython WASI']}
controls=[
(program('let a = 6; std::io::printf("%i", a * 7);'),'42'),
(program('let a=1; let b=3; for 0 .. 3 { a+b |> (a=b,b=$); } std::io::printf("%i/%i",a,b);'),'7/11'),
('import "io.csp";\nfn scale(n: i32): i32 { <- 3*n+1; }\nfn main(): i32 { std::io::printf("%i", scale(4)); <- 0; }\n','13'),
(cspydr('abc"de\\f\n%g\n'),'abc"de\\f\n%g\n')]
def register(reg):
    reg('cspydr','python',['-B','/tools/orbit08a.py'],controls,'github.com/spydr06/CSpydr/tree/f0eea9beae91934ce30e9efc8537348554e29c8c')
