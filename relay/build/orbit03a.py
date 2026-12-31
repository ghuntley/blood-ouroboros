def wing(s):
    assert s.isascii() and s.endswith('\n')
    text=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('{','\\{').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
    return 'let message = "'+text+'";\nlog("{message}");\n'
wrap={'wing':wing}
labels={'wing':['Wing','Wing preflight bindings, arrays and interpolation subset / CPython WASI']}
tests=[
 ('let var total = 0; for n in [1,2,3] { total += n * 7; } log("{total}");','42\n'),
 ('let var value = 1; for i in 1..5 { value = value * i; } log("factorial={value}");','factorial=24\n'),
 ('let names = ["red","green"]; for name in names { log("{name}: {name.length}"); }','red: 3\ngreen: 5\n'),
 (wing('"abc"\\{x}\n\t123\n'),'"abc"\\{x}\n\t123\n')]
def register(reg):
    reg('wing','python',['-B','/tools/orbit03a/wing.py'],tests,'www.winglang.io/docs/api/language-reference')
