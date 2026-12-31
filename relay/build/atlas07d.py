import json
def coralzy(s):
    assert s.isascii() and not any(k in s for k in ('\r','\f','\b','\0'))
    return 'Put '+json.dumps(s)+' to output\n'
wrap={'coralzy':coralzy}
labels={'coralzy':['Coral (zyBooks)','Coral integer and control flow subset / CPython WASI']}
controls=[
('integer i\ninteger s\nfor i = 1; i <= 5; i = i+1\n   s = s + i*i\nPut s to output\n','55'),
('integer i\ni = 3\nwhile i > 0\n   Put i to output\n   i = i-1\n','321'),
('integer x\nx = 9\nif x < 0\n   Put "negative" to output\nelseif x % 2 == 1\n   Put "odd" to output\nelse\n   Put "even" to output\n','odd'),
(coralzy('a"b\\c\nline'),'a"b\\c\nline')]
def register(reg):
    reg('coralzy','python',['-B','/tools/atlas07d/coral.py'],controls,'esolangs.org/wiki/Coral_(zyBooks)')
