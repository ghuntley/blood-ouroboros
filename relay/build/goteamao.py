from json import dumps
from goteaml import line
def q(s):return dumps(line(s),ensure_ascii=False)
def xelf(s):
 return "'"+q(s)[1:-1].replace(chr(92)+'"',chr(92)+'u0022').replace("'",chr(92)+'u0027')+"'\n"
def baby(s):
 assert '"' not in s
 return '"'+line(s)+'";\n'
def golsp(s):
 assert '%' not in s and '\\' not in s
 return 'printf '+dumps(s,ensure_ascii=False).replace(chr(92)+'n',chr(10))+'\n'
def radon(s):
 assert '\\' not in s
 return 'print '+q(s)+'\n'
wrap={
 'bolehlang':lambda s:'eh '+q(s)+';\n',
 'golsp':golsp,
 'radon':radon,
 'goscript':lambda s:q(s)+'\n',
 'xelf':xelf,
 'baby':baby,
}
rows=[
 ('bolehlang','bolehlang','kooixh/bolehlang','eh 6 * 7;'),
 ('golsp','Golsp','AjayMT/golsp','printf "%v\\n" [* 6 7]'),
 ('radon','Radon','zac-garby/radon','print 6 * 7'),
 ('goscript','GoScript','gogim1/goscript','if 1 then 42 else 0'),
 ('xelf','Xelf','mb0/xelf-go','(mul 6 7)'),
 ('baby','Baby','Youssef-Mak/baby-interpreter','let f=fun(x){return x*7;}; if ([1,2] =*= [1,2]) { f(6); } else { 0; };'),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamao'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
