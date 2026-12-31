import json
def encode(s):
    assert s.endswith('\n') and s.isascii()
    return 'main () =\n    println! '+json.dumps(s[:-1])+'\n'
wrap={'ogu':encode}
labels={'ogu':['Ogú','Ogú guarded range and pipeline subset / CPython WASI']}
controls=[('par! i\n| i % 2 == 0 = println! "even"\n| otherwise = println! i\nmain () =\n[1..3] |> par!','1\neven\n3\n'),('three! n\n| n % 3 == 0 = println! f"${n} FIZZ"\n| otherwise = println! "ok"\nmain () =\n[2..4] |> three!','ok\n3 FIZZ\nok\n'),('main () =\nprintln! 98','98\n'),(encode('Q\n"\\\n'),'Q\n"\\\n')]
bad='main () =\n[3..6] |> bad!'
def register(reg):
    reg('ogu','python',['-B','/tools/spire48620f.py'],controls,'esolangs.org/w/index.php?title=Og%C3%BA&oldid=169831')
