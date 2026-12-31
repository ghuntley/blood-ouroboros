import json
def encode(s):
    return 'def main() -> int:\n    print('+json.dumps(s,ensure_ascii=False)+')\n    return 0\n'
wrap={'yaksha':encode}
labels={'yaksha':['Yaksha','Independent Yaksha integer and text subset / CPython WASI']}
controls=[
 ('def main() -> int:\n    x: int = 6\n    y = 7\n    println(x * y)\n    return 0\n','42\n'),
 ('def main() -> int:\n    n = 4\n    while n > 0:\n        print(n)\n        n = n - 1\n    return 0\n','4321'),
 ('def main() -> int:\n    a = 3\n    if a % 2 == 0:\n        println("even")\n    else:\n        println("odd")\n    return 0\n','odd\n'),
 (encode('y\n"z"\t\\1'),'y\n"z"\t\\1')]
def register(reg):
    reg('yaksha','python',['-B','/tools/atlas23b/yaksha.py'],controls,'github.com/YakshaLang/Yaksha/tree/272d38edece4673d148ae4c8cf0eac5ce516f8da')
