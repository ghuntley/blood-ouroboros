from json import dumps
def jsondotlang(s):
 assert not s.startswith('$')
 return '[("print",'+dumps(s,ensure_ascii=False)+')]\n'
wrap={'jsondotlang':jsondotlang}
labels={'jsondotlang':['JSON.Lang','Salah-refaee/JSONdotLang']}
def register(reg):
 reg('jsondotlang','python',['-B','/tools/pyilaa/run.py'],[('[("var","n",6),("print",("*","$n",7))]\n','42'),(jsondotlang('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/Salah-refaee/JSONdotLang')
