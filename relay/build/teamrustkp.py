from json import dumps
import re
def sundascript(s):
    assert s.endswith('\n')
    sizes=(65536,4096,256,16)
    pairs=[('~b'+str(i)+'!',k) for i,k in enumerate(sizes)]
    assert all(m not in s for m,k in pairs)
    def pack(match):
        n=len(match.group())
        chunks=[]
        for m,k in pairs:
            q,n=divmod(n,k)
            chunks.append(m*q)
        return ''.join(chunks)+chr(92)*n
    body=re.sub(r'\\+',pack,s[:-1])
    check=body
    pre='simpen b0 = "\\\\";\n'
    for i in range(1,17):
        pre+=f'simpen b{i} = b{i-1} + b{i-1};\n'
    code=dumps(body,ensure_ascii=False)
    for m,k in reversed(pairs):
        if m in body:
            check=check.replace(m,chr(92)*k)
            code+='.gentos("'+m+'", b'+str(k.bit_length()-1)+')'
    assert check==s[:-1]
    return pre+'citak('+code+');\n'
wrap={'sundascript':sundascript}
labels={'sundascript':['Sunda Script','itskuswandi/sunda-script']}
def register(reg):
    reg('sundascript','teamrustkp',[],[
        ('simpen data = [6]; pancen tujuh(n) { wangsul n * 7; } citak(data.petakeun(tujuh)[0]);','42\n'),
        ('citak("abcabc".gentos("ab","HELLO"));','HELLOcHELLOc\n'),
        (sundascript('abc'+'\\'*320+'z\n'),'abc'+'\\'*320+'z\n')
    ],'github.com/itskuswandi/sunda-script')
