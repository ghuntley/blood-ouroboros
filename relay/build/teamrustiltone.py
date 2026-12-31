import json
def iltone(s):
    assert s.endswith('\n')
    return 'main { (print '+json.dumps(s[:-1],ensure_ascii=False)+') }\n'
wrap={'iltone':iltone}
labels={'iltone':['Interpreted Lang Test 1','SelfMadeSystem/ILT1']}
def register(reg):
    reg('iltone','teamrustiltone',[],[
        ('const twice fn(x) { (* x 2) } main { (print (twice 21)) }','42\n'),
        ('main { let arr [3, 7, 2] (print (get arr 1)) }','7\n'),
        (iltone('hello "世界"\na\\b\n'),'hello "世界"\na\\b\n')],'github.com/SelfMadeSystem/interpreted-lang-test/tree/c075684421398ac25b38e17ec00cfdb753635775/ilt1')
