import json
def lesma(s):
    assert s.endswith('\n')
    return 'let text: str = '+json.dumps(s[:-1],ensure_ascii=False).replace('$','\\$')+'\nprint(text)\n'
wrap={'lesma':lesma}
labels={'lesma':['Lesma','Ouroboros Lesma scalar subset / CPython WASI']}
controls=[('var year = 2019\nyear += 7\nprint("Lesma ' + '$' + '{year}")\n','Lesma 2026\n'),('let value: int = 2 ** 5 + 10\nprint(value)\nprint(7 / 2)\n','42\n3\n'),('let s = "  hé  ".trim()\nprint(s.len())\nprint("world".toUpper())\n','3\nWORLD\n'),(lesma('Hi "X"\\\nabc\n'),'Hi "X"\\\nabc\n')]
def register(reg):
    reg('lesma','python',['-B','/tools/atlas51a/main.py'],controls,'github.com/alinalihassan/Lesma/tree/23047dd4db8fa678c7e7ecc7a7b23187c616dccd')
