from json import dumps
import re
def soil(s):
    assert s.endswith('\n')
    sizes=(65536,4096,256,16)
    pairs=[('~z'+str(i)+'!',k) for i,k in enumerate(sizes)]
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
    bindings='(b0 "\\\\")'
    for i in range(1,17):
        bindings+=f' (b{i} (str b{i-1} b{i-1}))'
    code=dumps(body,ensure_ascii=False)
    for m,k in reversed(pairs):
        if m in body:
            check=check.replace(m,chr(92)*k)
            code='(string-replace '+code+' "'+m+'" b'+str(k.bit_length()-1)+')'
    assert check==s[:-1]
    return '(defun main () (let ('+bindings+') '+code+'))\n'
wrap={'soil':soil}
labels={'soil':['Soil','ajmwagar/soil-rust']}
def register(reg):
    reg('soil','teamrustkq',[],[
        ('(defun main () (nth 2 (range 40 46)))','42\n'),
        ('(defun main () (string-replace "a-b" "-" "_"))','a_b\n'),
        (soil('x\nz\n'),'x\nz\n')
    ],'github.com/ajmwagar/soil-rust')
