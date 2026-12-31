from json import dumps
from goteaml import line
def q(s):return dumps(line(s),ensure_ascii=False)
def gaddis(s):return 'Module main()\nDisplay '+q(s).replace(chr(92)+'"',chr(92)+'u0022')+'\nEnd Module\n'
wrap={'goya':lambda s:'func main() { println('+q(s)+') }\n','gaddis':gaddis}
rows=[
 ('goya','Goya','supanygga/goya','func main() { println(6*7) }'),
 ('gaddis','Gaddis','dragonsinth/gaddis','Module main()\nDisplay 6*7\nEnd Module\n'),
]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteambg'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
