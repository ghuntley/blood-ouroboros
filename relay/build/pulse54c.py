def encode(s):
 assert s.endswith('\n') and '"' not in s and '//' not in s and '\n' not in s[:-1]
 return 'print "'+s[:-1]+'"\n'
wrap={'shelflife':encode}
labels={'shelflife':['Shelflife','railstracks/kestrel-shelflife v1.0 / CPython WASI']}
t="print('a\\nb')\n"
controls=[('let a = 5\nlet b = 2\nprint a\nprint b\n','5\n?\n'),('let x = 6\nremember x\nlet y = 7\nlet z = x * y\nprint z\nforget x\nprint x\n','42\n?\n'),('let a = 1\nremember a\nwhile a < 4 do\nprint a\na = a + 1\nend\n','1\n2\n3\n'),(encode(t),t)]
negative='remember absent\n'
def register(reg):
 reg('shelflife','python',['-B','/tools/pulse54c/shelfrun.py'],controls,'github.com/railstracks/kestrel-shelflife/tree/600c13a33f73072bcf93f373578986f6f8f2d6de')
