def encode(s):
    assert s.endswith('\n') and '"' not in s
    return '>be me\n'+''.join('>mfw "'+line+'"\n' for line in s[:-1].split('\n'))+'>thank mr skeltal\n'
wrap={'greentext':encode}
labels={'greentext':['Greentext','procedural main subset / CPython WASI']}
def main(s):
    return '>be me\n'+s+'\n>thank mr skeltal\n'
controls=[
(main('>be x like 3\n>inb4 x < 6\n>mfw x\n>be x like x + 1\n>done inb4'),'3\n4\n5\n'),
(main('>inb4 i from 10 to 0 by -2\n>mfw i\n>done inb4'),'10\n8\n6\n4\n2\n'),
(main('>inb4 j from 1 to 4\n>implying j % 2 is 0\n>mfw "even"\n>or not\n>mfw "odd"\n>done implying\n>done inb4'),'odd\neven\nodd\n'),
(main('>be x like 3 * 5 + 7\n>mfw x > 20, x'),' :^) 22\n'.lstrip())]
def register(reg):
    reg('greentext','python',['-B','/tools/atlas00e/greentext.py'],controls,'github.com/jfeng41/greentext/tree/f474c2525e9995ae64878b50cde26a7294d36416')
