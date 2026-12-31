import json
fmt='extern function printf(fmt: string, ...) -> i32 from "<stdio.h>";'
puts='extern function puts(c: string) -> i32 from "<stdio.h>";'
def main(body):
    return 'function main() -> i32 { '+body+' return 0; }\n'
def encode(s):
    assert s.endswith('\n') and s.isascii()
    return puts+main('puts('+json.dumps(s[:-1])+');')
wrap={'insert20':encode}
labels={'insert20':['Insert','Insert typed functions and stdio subset / CPython WASI']}
controls=[
(fmt+'function twice(x: i32) -> i32 { return x*2; }'+main('printf("%d",twice(21));'),'42'),
(fmt+main('let v: i32 = 4; while v > 0 { printf("%d",v); v = v - 1; }'),'4321'),
(puts+'static x: i32 = 8;'+main('if x == 8 { puts("ok"); } else { puts("no"); }'),'ok\n'),
(fmt+'const n: i32 = 6;'+main('let x: i32 = n * n; printf("x=%d",x);'),'x=36'),
(encode('Hi "Q"\\\nY\n'),'Hi "Q"\\\nY\n')]
bad=puts+main('let i: i32 = "x"; puts("fail");')
def register(reg):
    reg('insert20','python',['-B','/tools/pulse20d.py'],controls,'github.com/uellenberg/Insert/tree/347575d1bef41f04306f63dd373b8e88696fb226')
