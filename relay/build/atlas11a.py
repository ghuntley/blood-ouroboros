import json
def savi(s):
    return ':actor Main\n  :new (env Env)\n    env.out.write('+json.dumps(s,ensure_ascii=False)+')\n'
wrap={'savi':savi}
labels={'savi':['Savi','Independent Savi Main actor subset / CPython WASI']}
controls=[
(':actor Main\n  :new (env)\n    env.out.write("Hello, ")\n    env.out.print("World!")\n','Hello, World!\n'),
(':actor Main\n  :new (env Env)\n    msg = "abcdef"\n    env.out.print(msg.trim(1, 4))\n    env.out.print("size=\\(msg.size)")\n','bcd\nsize=6\n'),
(':actor Main\n  :new (env Env)\n    n = 7\n    env.out.print("product \\(6 * n)")\n','product 42\n'),
(savi('a"b\nc\\d\tλ\n'),'a"b\nc\\d\tλ\n')]
def register(reg):
    reg('savi','python',['-B','/tools/atlas11a/main.py'],controls,'github.com/savi-lang/savi/tree/946dc4eab2e2a98e7b6c1d22f1013b04d5adf949')
