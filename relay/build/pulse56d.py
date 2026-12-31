import json
def encode(s):
    assert s.endswith('\n')
    return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'wasaya':encode}
labels={'wasaya':['Wasaya','block and expression subset / CPython WASI']}
controls=[
('local x = 0\nwhile x < 3 do\n x += 1\n print(f"i={x}")\nend\n','i=1\ni=2\ni=3\n'),
('x = 10\nif x > 10:\n print("big")\nelseif x == 10:\n print("ten")\nelse:\n print("small")\nendif\n','ten\n'),
('x = 67\nrepeat\n x -= 1\n print(chr(x))\nuntil x == 65\n','B\nA\n'),
('local sum = 0\nfor i = 1,6 do\n sum += i\nend\nprint(sum)\n','21\n')]
def register(reg):
    reg('wasaya','python',['-B','/tools/pulse56d/wasaya.py'],controls,'esolangs.org/w/index.php?title=Wasaya&oldid=148111')
