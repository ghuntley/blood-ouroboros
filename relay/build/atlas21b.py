import json
def wu(s):
    assert s.endswith('\n')
    return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'wu':wu}
labels={'wu':['Wu','Wu declarations and flow control / independent CPython WASI subset']}
controls=[('a := 1\nwhile a < 4 {\n print(a)\n a = a + 1\n}\n','1\n2\n3\n'),('i: int = 0\nfor 7 {\n i += 6\n}\nprint(i)\n','42\n'),('name: str = "green"\nif 2 + 3 * 4 == 14 {\n print(name)\n}\n','green\n'),('m := 3\nprint((m + 4) * 6)\n','42\n')]
def register(reg):
    reg('wu','python',['-B','/tools/atlas21b/wu.py'],controls,'github.com/wu-lang/wu/tree/04c953a68a612d5530c1ec45f49ec98db6e3967a')
