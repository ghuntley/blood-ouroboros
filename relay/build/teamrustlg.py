def worm(s):
    assert s.endswith('\n')
    body=s[:-1]
    pairs=[('#',34),('%',92),('&',96),('$',10)]
    assert all(m not in body for m,_ in pairs) and '\r' not in body
    for marker,code in pairs:
        body=body.replace(chr(code),marker)
    expr='`'+body+'`'
    for marker,code in pairs:
        if marker in body:
            expr='replace('+expr+', `'+marker+'`, chr('+str(code)+'))'
    return 'fn main() ! io { print('+expr+') }\n'
wrap={'worm':worm}
labels={'worm':['Worm','viperxlinux/worm']}
def register(reg):
    reg('worm','teamrustlg',[],[
      ('fn mul(n: Int) -> Int { n * 7 }\nfn main() ! io { print(mul(6)) }','42\n'),
      ('fn main() ! io { print(`hello`) }','hello\n'),
      (worm('foo"bar\nbaz\n'),'foo"bar\nbaz\n')
    ],'github.com/viperxlinux/worm')
