from json import dumps as q
def psalm(s):
 assert s.endswith(chr(10))
 s=s[:-1]
 return 'O Lord provide me with the Canon of Praise.\n\nThe message sings '+chr(34)+s+chr(34)+'\n\nSing of message.\n\nGlory be unto God forevermore.'
def yomi(s):
 return 'label start {\n  @display('+q(s)+')\n}\n'
def urd(s):
 return 'label start {\n narrator: '+q(s)+'\n}\n'
wrap={'tokay':q,'trlang':lambda s:q(s)+' de','psalmic':psalm,'urd':urd,'yomi':yomi}
rows=[
 ('tokay','Tokay','tokay','tokay-lang/tokay',('6 * 7','42'),('"hi"','hi')),
 ('trlang','Tr-lang','tr-lang','kaiserthe13th/tr-lang',('6 7 * de','42'),('"hi" de','hi')),
 ('psalmic','Psalmic','psalmic','Jasiri-w/psalmic-lang',('O Lord provide me with the Canon of Praise.\nThe nights are numbered.\nLord may you provide n.\nMy n bears ten nights, ten unto which we count.\nSing of n.\nGlory be unto God forevermore.','10\n'),(psalm('hi\n'),'hi\n')),
 ('urd','Urd','urd','metdxt/urd',('label start {\n if true { narrator: "yes" }\n}\n','yes'),(urd('hi'),'hi')),
 ('yomi','yomi','yomi-core','lovelygenerator/yomi-lang',(yomi('${6*7}'),'42'),(yomi('hi'),'hi')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrusti',[n],[a,b],'github.com/'+url)
