def enc(s):
 assert s.endswith('\n') and s.isascii()
 return "print('"+s[:-1].encode('unicode_escape').decode().replace("'","\\'")+"')\n"
wrap={'kojilang19':enc}
labels={'kojilang19':['Koji','Typed immutable and mutable scalar bindings and console statements / CPython WASI']}
controls=[("immut message: string = 'Hi'\nprint(message)",'Hi\n'),('mut n = 2\nn += 5\nprint(n * 6)','42\n'),('immut k: int = 23\nprint(k % 4)','3\n'),(enc('ab\ncd\n'),'ab\ncd\n')]
reject='immut a = 10\na = 3'
def register(reg):reg('kojilang19','python',['-B','/tools/spr52019e/main.py'],controls,'github.com/koji-language/koji/blob/main/doc/variable-types.md')
