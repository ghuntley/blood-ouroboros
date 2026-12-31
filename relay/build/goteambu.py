from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def drylang(s):
 assert chr(96) not in s
 return 'pt '+chr(96)+line(s)+chr(96)+'\n'
def lorikeet(s):
 return 'say('+q(s).replace('\\"','\\x22')+');\n'
wrap={'drylang':drylang,'lorikeet':lorikeet,'runern':lambda s:'print('+q(s).replace('{','\\{').replace('}','\\}')+');\n'}
rows=[
 ('drylang','dryLang','drylangg/drylang','x 6\npt x * 7'),
 ('lorikeet','Lorikeet','domsim1/lorikeet','let mut pie = 6; pie = pie * 7; say(pie);'),
 ('runern','Rune (.rn)','kryptamine/rune','for x in 6..7 { print(x*7); }')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteambu'+n,[],[(a,'42\n'),(wrap[n]('a"b\\c{hi}\n'),'a"b\\c{hi}\n')],'github.com/'+url)
