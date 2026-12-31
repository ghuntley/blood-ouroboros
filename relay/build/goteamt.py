from json import dumps
from goteaml import line
def q(s):return dumps(line(s),ensure_ascii=False)
def antilang(s):
 assert '$' not in s
 return ',{$'+line(s)+'$}print\n'
def mareal(s):
 assert '"' not in s
 return '_ (put "'+s+'")\n'
def qlang(s):
 assert "`" not in s
 return 'println(`'+line(s).replace('"','`+string(34)+`')+'`)'
wrap={
 'antilang':antilang,
 'mareal':mareal,
 'geats':lambda s:'print('+q(s)+');\n',
 'minimum':lambda s:'!print '+q(s)+'\n',
 'qgo':qlang,
}
rows=[
 ('antilang','AntiLang','SirusCodes/AntiLang',(',{6*7}print','42\n')),
 ('mareal','Mareal','mandriota/mareal',('_ (put (* 6 7))','42.000000')),
 ('geats','Geats','reyhanaarch64/geats-lang',('print(6*7);','42\n')),
 ('minimum','Minimum','rpyth/minimum',('!print 6*7','42\n')),
 ('qgo','Q Language','xushiwei/qlang',('println(6*7)','42\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamt'+('qlang' if n=='qgo' else n),[],[a,(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
