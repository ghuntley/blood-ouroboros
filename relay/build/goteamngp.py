from goteaml import line
def mtcl(s):return 'puts {'+line(s)+'}\n'
wrap={'mtcl':mtcl}
labels={'mtcl':['mtcl','nilium/mtcl']}
def register(reg):
 reg('mtcl','goteamngpmtcl',[],[('puts [len {abc}]\n','3\n'),(mtcl('a b\n'),'a b\n')],'github.com/nilium/mtcl')
