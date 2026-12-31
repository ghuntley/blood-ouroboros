from json import dumps
from goteaml import line
def q(s):return dumps(line(s),ensure_ascii=False)
wrap={
 'uddin':lambda s:'fun main():\n print('+q(s)+')\nend\n',
 'fluxlang':lambda s:'print('+q(s)+');\n',
 'ezlang':lambda s:'cmd_print '+q(s)+'\n',
 'goonlang':lambda s:'puts '+q(s)+'\n',
 'nusa':lambda s:'tulis '+q(s)+'\n',
}
rows=[
 ('uddin','Uddin-Lang','bonkzero404/uddin-lang',('fun main():\n print(6*7)\nend','42\n')),
 ('fluxlang','Flux','pranavms13/flux-lang',('print(6*7);','42\n')),
 ('ezlang','EZLang','minkaf/ezlang',('cmd_print 6*7','42\n')),
 ('goonlang','Goonlang','aniku-dev/goonlang',('puts 6*7','42\n')),
 ('nusa','Nusa','seraphimhub/Nusa',('tulis 6*7','42\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteams'+n,[],[a,(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
