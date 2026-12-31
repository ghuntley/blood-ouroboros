from json import dumps as q
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def raw(s):
 assert '"' not in s
 return '"'+s+'"'
wrap={
 'egg':lambda s:'if(True,'+raw(s)+',"")','fomo':lambda s:raw(s)+'+""','blisp':lambda s:'(out '+q(s)+')',
 'sapphire':lambda s:'print '+q(lf(s),ensure_ascii=False)+'\n',
 'kinetik':lambda s:'print("'+lf(s).replace('"','"+string.char(34)+"')+'")\n',
 'mimas':lambda s:'print('+q(lf(s))+');\n',
}
rows=[
 ('egg','Egg','egglang','sokorototo/egglang',('sum(15, 27)','42'),('"hi"','hi')),
 ('fomo','Fomoscript','fomoscript','Ruddle/fomoscript',('6*7','42'),('"hi"','hi')),
 ('blisp','BLisp','blisp','ytakano/blisp',('(out (if (> 3 2) "yes" "no"))','yes'),('(out "hi")','hi')),
 ('sapphire','Sapphire','sapphire-lang','sapphire-project/sapphire',('print 6 * 7','42\n'),('print "hi"','hi\n')),
 ('kinetik','Kinetik','kinetik-embed','kinetik-gg/kinetik-lang',('print(6 * 7)','42\n'),('print("hi")','hi\n')),
 ('mimas','Mimas','mimas','imlazyeye/mimas',('print(6 * 7);','42\n'),('print("hi");','hi\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrusth',[n],[a,b],'github.com/'+url)

def single_quotes(wrap):
 from goteamd import clean
 for n in ['roy','gorilla']:
  prev=wrap[n]
  wrap[n]=lambda s,p=prev:p(s).replace(q(s),clean(s))
