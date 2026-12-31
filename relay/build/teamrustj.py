from json import dumps as q
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def air(s):
 return "'"+s.replace("'","'[X27]'").replace('"',"'[X22]'").replace(chr(10),"'[lf]'")+"'"
def charon(s):
 assert '"' not in s
 return '"'+s+'"'
wrap={
 'lumen':lambda s:'print('+q(s)+');',
 'spl':lambda s:q(s)+' print',
 'air':air,
 'charon':charon,
 'doge':lambda s:'bark '+q(lf(s)).replace('{',r'\{').replace('}',r'\}')+'\nwow\n',
}
rows=[
 ('lumen','Lumen','lumen-lang','fzlzjerry/lumen',('print(6 * 7);','42'),('print("hi");','hi')),
 ('spl','SPL','spl','tudbut/spl',('6 7 * print','42'),('"hi" print','hi')),
 ('air','Air','airlang','LambdaAlpha/airlang_rs',('6 * 7','42'),('"hi"','hi')),
 ('charon','Charon','charon_core','charon-lang/core',('6 7 mul','42'),('"hi"','hi')),
 ('doge','Doge','doge-interp','DogeLanguage/doge',('bark 6 * 7\nwow','42\n'),('bark "hi"\nwow','hi\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrustj',[n],[a,b],'github.com/'+url)
