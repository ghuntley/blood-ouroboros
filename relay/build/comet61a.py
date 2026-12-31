def sub(lines):
    return 'Sub AppStart (Args() As String)\n'+lines+'\nEnd Sub\n'
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return sub('\n'.join('Log("'+line.replace('"','""')+'")' for line in s[:-1].split('\n')))
wrap={'b4x':encode}
labels={'b4x':['B4X','B4J console entrypoint, Map and Log / CPython WASI']}
controls=[
(sub('Dim m As Map = CreateMap("blue": 5, "green": 7)\nm.Put("blue", 6)\nLog(m.Get("green") * m.Get("blue"))'),'42\n'),
(sub('Dim names As Map\nnames.Initialize\nnames.Put("key", "value")\nFor Each k As String In names.Keys\n Log(k & "=" & names.Get(k))\nNext'),'key=value\n'),
(sub('Dim total As Int = 0\nDim n As Int\nFor n = 1 To 4\ntotal = total + n * n\nNext\nLog(total)'),'30\n'),
(encode('abc"def\\\n\nlast\n'),'abc"def\\\n\nlast\n')]
def register(reg):reg('b4x','python',['-B','/tools/comet61a.py'],controls,'www.b4x.com/b4j/help/core.html')
