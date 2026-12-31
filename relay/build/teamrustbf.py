from json import dumps
def quote(s):return dumps(s,ensure_ascii=False)
def textwrite(s):return quote(s).replace('{','\\{').replace('}','\\}')
wrap={'lep':lambda s:'car (list '+quote(s)+')','textwrite':textwrite,'laconic':lambda s:'[s'+s+']'}
rows=[
 ('lep','Lep','tsavola/lep',('+ 1 2 3','6'),('car (list "Hi")','Hi')),
 ('textwrite','TextWrite','Fast-Text-editor/Fast-text-editor',('6*7','42'),('join(["x","y"],"")','xy')),
 ('laconic','Laconic','KoenLBekx/laconic',('*+4 2 3','18.000000'),('+ [sHi] [s!]','Hi!'))]
labels={n:[name,name+' Rust'] for n,name,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'teamrustbf',[n],[a,b],'github.com/'+url)
