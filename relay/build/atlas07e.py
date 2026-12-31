def inse(s):
    assert s.endswith('\n') and '\\n' not in s
    depth=0
    for ch in s:
        depth+=(ch=='[')-(ch==']')
        assert depth>=0
    assert depth==0
    return 'set ['+s[:-1]+'\\n] &1&.out &1&.\n'
wrap={'inse':inse}
labels={'inse':['Inse','Inse memory and code execution subset / CPython WASI']}
controls=[
('set /6/ &0&.add &0& /36/ &2&.out &2&.\n','42'),
('set /3/ &0&.set [out &0&.sub &0& /1/ &0&.sgn &0& &1&.mul &8& &1& &8&.run &8&.] &8&.run &8&.\n','321'),
('run [out [Hi].fin.out [miss].].out [!].\n','Hi!'),
('sub [abcabc] [b] &4&.out &4&.\n','acac'),
('out &99&.\n','out &99&.\n'),
(inse('a[b]c\n'),'a[b]c\n')]
def register(reg):
    reg('inse','python',['-B','/tools/atlas07e/inse.py'],controls,'github.com/BurningApparatus/inse/tree/cbb1233c4347e042ead2e8ea1362acef53735464')
