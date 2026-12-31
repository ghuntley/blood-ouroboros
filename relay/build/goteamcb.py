from goteaml import line
def gosong(s):
 t=line(s)
 assert '@@QG@' not in t and '@@LG@' not in t
 t=t.replace('"','@@QG@').replace('{','@@LG@')
 return 'import "GS/af" {fnc main{ print(replace(replace("'+t+'","@@QG@",split("\\"","")[1]),"@@LG@",split(str({}),"")[0])) }}\n'
def demolang(s):
 assert '"' not in s and "'" not in s
 return 'println("'+line(s)+'")\n'
wrap={'gosong':gosong,'demolang':demolang}
rows=[
 ('gosong','GoSong','Natarizki/gs-lang','{ fnc main { print(6*7) } }'),
 ('demolang','DemoLanguage','IStrangers/DemoLanguage','println(6*7)')]
labels={n:[name,url] for n,name,url,_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamcb'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
