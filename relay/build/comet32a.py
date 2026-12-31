"""Fünke. Quoted strings are uninterpreted."""
def encode(s):
 assert s.isascii() and '"' not in s and '\n' not in s
 return 'emit(a) = $(a)\nemit("'+s+'")\n'
wrap={'funke':encode}
labels={'funke':['Fünke','Fünke recursive function and conditional interpreter / Python WASI']}
controls=[
 ('double(x) = +(x,x)\n$(double(21))','42'),
 ('run(n) = $(n),!(n,0,run(-(n,1)))\nrun(3)','3210'),
 ('f(a,b) = c = *(a,b),$(c),$(+(a,b))\nf(4,5)','209'),
 ('=(2,3,$("bad")),!(3,4,$("ok"))','ok'),
 ('>(1,2,$("lt")),<(2,1,$("gt"))','ltgt'),
 (encode('abc# (,)\u005c\u005cx'),'abc# (,)\u005c\u005cx')]
bad=['$(unknown)','f(x) = $(x)\nf(2,3)','$(1','$(/(1,0))']
def register(reg):reg('funke','python',['-B','/tools/comet32a/funke.py'],controls,'esolangs.org/w/index.php?title=F%C3%BCnke&oldid=72902')
