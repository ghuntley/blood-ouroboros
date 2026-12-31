import json
def encode(s):
    assert all(ord(c)>=32 or c in '\n\t\b\r' for c in s)
    return 'printn('+json.dumps(s,ensure_ascii=False)+');\n'
wrap={'gelgenius':encode}
labels={'gelgenius':['GEL Genius','Genius Extension Language scalar functions / CPython WASI']}
tests=[('a=3;b=5;print(a^2+b^2);','34\n'),
       ('function f(x)=if x==0 then 1 else x*f(x-1);printn(f(5));','120'),
       ('printn(gcd(210,84));','42'),
       ('function area(a,b)=a*b/2;print(area(3,5));','15/2\n'),
       ('printn(if 3<5 then "yes" else "no");','yes'),
       ('print(Factorial(4));','24\n'),
       (encode('x"y\\z\t\n'),'x"y\\z\t\n')]
def register(reg):
    reg('gelgenius','python',['-B','/tools/nova28d/gel.py'],tests,'www.jirka.org/genius-documentation/ch05.html')
payload='a\n\r\b\t\\"'
bad=['function f(x)=x+1;print(f(2,3));','printn(unbound);','1=3;']
