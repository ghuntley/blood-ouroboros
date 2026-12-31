def sub(code):
    return 'Sub Initialize\n'+code+'\nEnd Sub\n'
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return sub('\n'.join('Print "'+line.replace('"','""')+'"' for line in s[:-1].split('\n')))
wrap={'lotusscript':encode}
labels={'lotusscript':['LotusScript','LotusScript agent, tagged lists and ForAll / CPython WASI']}
controls=[
(sub('Dim words List As String\nwords("key") = "abc"\nForAll item In words\nPrint ListTag(item) & ":" & UCase(item)\nEnd ForAll'),'key:ABC\n'),
(sub('Dim score List As Integer\nDim total As Integer\nscore("A")=7\nscore("B")=5\nForAll n In score\ntotal=total+n\nEnd ForAll\nPrint CStr(total)'),'12\n'),
(sub('Dim x As String\nx = "gReEn"\nPrint UCase(x);\nPrint LCase(x)'),'GREENgreen\n'),
(encode('abc"def\\\n\nlast\n'),'abc"def\\\n\nlast\n')]
def register(reg):reg('lotusscript','python',['-B','/tools/comet61b.py'],controls,'help.hcl-software.com/dom_designer/14.5.1/basic/LSAZ_PRINT_STATEMENT.html')
