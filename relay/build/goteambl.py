from json import dumps
from goteaml import line
def aethium(s):
 return "print('"+dumps(line(s),ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27')+"')\n"
def xavi(s):
 assert '"' not in s
 return 'fn main():\n    ptln("'+line(s)+'")\n    return 0\n'
wrap={'aethium':aethium,'xavi':xavi,'english':lambda s:'Print '+dumps(line(s),ensure_ascii=False)+'.\n'}
rows=[
 ('aethium','Aethium','A-Solo-Engineer/Aethium','print(6*7)'),
 ('xavi','Xavi','praveenax/xavi','fn main():\n    ptln(6*7)\n    return 0'),
 ('english','English','Advik-B/english','Print 6 * 7.'),
]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteambl'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
