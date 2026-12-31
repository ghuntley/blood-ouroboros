import json
def main(body):return 'package main\nuse core\nmain :: () {\n'+body+'\n}\n'
def encode(t):
    assert t.isascii() and all(c in '\t\n\r' or 32<=ord(c)<127 for c in t)
    return main('core.print('+json.dumps(t)+');')
labels={'onyxwasm':['Onyx (wasm)','Independent Onyx scalar subset / CPython WASI']}
wrap={'onyxwasm':encode}
controls=[
 (main('n: i32 = 6; m := 7; core.println(n * m);'),'42\n'),
 (main('sum := 0; for i in 1 .. 7 { sum += i; } core.printf("sum={}!",sum);'),'sum=21!'),
 (main('n := 3; while n > 0 { core.print(n); n -= 1; }'),'321'),
 (main('x := 7; if x % 2 == 0 { core.print("even"); } else { core.print("odd"); }'),'odd'),
 (encode('hello\n"quoted"\\\t!'),'hello\n"quoted"\\\t!')]
def register(reg):reg('onyxwasm','python',['-B','/tools/nova16b/onyx.py'],controls,'github.com/onyx-lang/onyx/tree/0884c4c46134c3fa248577c547412704c4b2db31')
