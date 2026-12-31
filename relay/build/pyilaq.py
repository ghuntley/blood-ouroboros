def lovo(s):
 assert s.endswith('\n') and '"' not in s
 return ''.join('print("'+line+'");\n' for line in s[:-1].split('\n'))
wrap={'lovo':lovo}
labels={'lovo':['Lovo','Jonathan-Gonzalez0/Lovo']}
def register(reg):
 reg('lovo','python',['-B','/tools/pyilaq/run.py'],[('let n = 6; print(n * 7);','42\n'),(lovo('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/Jonathan-Gonzalez0/Lovo')
def inter_single(s):
 assert s.endswith('\n')
 bs,q=[x for x in '@~|%^' if x not in s][:2]
 text=s[:-1].replace('\\',bs).replace('"',q).replace("'","\\'").replace('\n','\\n')
 return f"print(join(split(join(split('{text}','{bs}'),'\\\\'),'{q}'),str([''])[1]))\n"
