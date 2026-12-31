from json import dumps
def lun(s):
 assert s.endswith('\n')
 marker=next(c for c in '@~|%^' if c not in s)
 text=s[:-1].replace('\\',marker)
 return 'print('+dumps(text,ensure_ascii=False)+'.replace('+dumps(marker)+','+dumps('\\')+'))\n'
wrap={'lun':lun}
labels={'lun':['Lun','Airi-official/lun']}
def register(reg):
 reg('lun','python',['-B','/tools/pyilac/run.py'],[('fn twice(n) { return n * 2 }\nprint(twice(21))\n','42\n'),(lun('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/Airi-official/lun')
