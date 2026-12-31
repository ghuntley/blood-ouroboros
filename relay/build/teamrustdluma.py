import json
def dluma(s):
    assert not any(c in s for c in '\r\b\f')
    assert s.endswith('\n')
    text=json.dumps(s[:-1],ensure_ascii=False).replace('&{',r'\u0026{')
    return 'void main() { print('+text+'); }\n'
wrap={'dluma':dluma}
labels={'dluma':['Luma (dylanisaiahp)','dylanisaiahp/luma']}
def register(reg):
    reg('dluma','teamrustdluma',[],[
        ('int twice(int n) { return n*2; } void main() { print(twice(21)); }','42\n'),
        ('void main(){ print("Hello 世界!"); }','Hello 世界!\n'),
        (dluma('abc\\nhi\n&{world}\n'),'abc\\nhi\n&{world}\n')],'github.com/dylanisaiahp/luma')

def dluma_single(s):
    assert s.endswith('\n') and not any(c in s for c in '\r\b\f')
    text=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\u0022').replace("'",r'\u0027')
    return "void main() { print('"+text+"'); }\n"
