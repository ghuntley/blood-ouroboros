from json import dumps as q
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
wrap={
 'ion':lambda s:q(s)+' + ""',
 'mica':lambda s:q(s),
 'mirux':lambda s:'print('+q(lf(s))+')\n',
 'bauble':lambda s:'print "'+lf(s).replace('"','" + as_char(34) + "')+'";\n',
 'rual':lambda s:"print("+lf(s)+")",
}
rows=[
 ('ion','Ion','ion-core','ionrs/ionrs',('6 * 7','42'),('"a" + "b"','ab')),
 ('mica','Mica','mica','liquidev/mica',('6 * 7','42'),('"hi"','hi')),
 ('mirux','MiruScriptX','miruscriptx','stiven-gjekaj/miruscriptx',('print(6 * 7)','42\n'),('print("hi")','hi\n')),
 ('bauble','Bauble','brainterpreter','dimasmith/brainterpreter',('print 6 * 7;','42\n'),('print "hi";','hi\n')),
 ('rual','Rual','rual-core','IovoslavIovchev/rual',('print(6 * 7)','42\n'),("print('hi')","'hi'\n")),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrustg',[n],[a,b],('gitlab.com/' if n=='rual' else 'github.com/')+url)
