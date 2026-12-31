import json
def main(stmts):
    return 'class Relay { public static void main(String[] args) { '+stmts+' } }\n'
def encode(s):
    assert s.isascii()
    return main('(String)->String copy = fun (String value)->String { return value; }; System.out.print(copy('+json.dumps(s)+'));')
wrap={'pizza':encode}
labels={'pizza':['Pizza','Independent higher-order Pizza expression interpreter / CPython WASI']}
controls=[
    (main('int a = 7; (int)->int scale = fun (int x)->int { return x*a; }; System.out.print(scale(6));'),'42'),
    (main('(int)->int dbl = fun (int x)->int { return x+x; }; (int)->int inc = fun (int n)->int { return n+1; }; System.out.println(dbl(inc(20)));'),'42\n'),
    (main('(String,String)->String pair = fun (String a,String b)->String { return b+":"+a; }; System.out.print(pair("A","B"));'),'B:A'),
    (encode('quote " slash \\ newline\n'), 'quote " slash \\ newline\n')]
def register(reg):
    reg('pizza','python',['-B','/tools/atlas26g/pizza.py'],controls,'pizzacompiler.sourceforge.net/doc/pizza-language-spec.pdf')
