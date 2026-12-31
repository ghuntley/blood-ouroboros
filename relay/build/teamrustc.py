from json import dumps as q
def java_expr(expr):
 return 'public class Relay { public static void main(String argv[]) { String z; z = ""; System.out.println(z+'+expr+'); } }\n'
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
wrap={
 'rexx':lambda s:"say '"+lf(s).replace("'","''")+"'\n",
 'java':lambda s:'public class Relay { public static void main(String argv[]) { String z; z='+q(lf(s))+'; System.out.println(z); } }\n',
 'passerine':lambda s:'println '+q(lf(s))+'\n',
 'spola':lambda s:'return '+q(s).replace('{','\\{').replace('}','\\}'),
 'pkl':lambda s:'answer = '+q(s),
}
rows=[
 ('rexx','REXX','patch-rexx','github.com/navicore/patch-rexx',('say 6*7','42\n'),("say reverse('xyz')","zyx\n")),
 ('java','Java','Jzero compiler + VM (Java subset)','github.com/jafar75/jzero-rs',(java_expr('6*7'),'42\n'),(java_expr('"hi" + "!"'),'hi!\n')),
 ('passerine','Passerine','passerine','github.com/vrtbl/passerine',('println (6 * 7)','42\n'),('x = "abc"\nprintln x','abc\n')),
 ('spola','Spola','spola','github.com/AndreaAcanfora/spola',('let x = 6 * 7\nreturn "{x}"','42'),('let y = "hi"\nreturn "{y}!"','hi!')),
 ('pkl','Pkl','pklr','github.com/jdx/pklr',('answer = "a" + "b"','ab'),('x = "XYZ"\nanswer = x.toLowerCase()','xyz')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrustc',[n],[a,b],url)
