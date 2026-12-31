from json import dumps
def nbcl(s):
 return 'write('+dumps(s,ensure_ascii=False)+')\n'
wrap={'nbcl':nbcl}
labels={'nbcl':['NBCL','NBCL-Lang/nbcl']}
def register(reg):
 reg('nbcl',"teamrustic",[],[('write([6,7][0] * 7)', '42'), ('write("Hi")', 'Hi'), ('write("a\\nb")', 'a\nb')],'github.com/NBCL-Lang/nbcl')
