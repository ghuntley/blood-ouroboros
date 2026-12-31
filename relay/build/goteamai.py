from json import dumps
from goteaml import line
def q(s):return dumps(line(s),ensure_ascii=False)
def raw(s):
 assert '"' not in s and '\n' not in line(s)
 return '"'+line(s)+'"\n'
def owl(s):
 def piece(x):return "'"+x.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')+"'"
 return "+bytes.bufToString(bytes.bufFromHex('22'))+".join(piece(x) for x in line(s).split('"'))+'\n'
wrap={
 'owlexpr':owl,
 'qiushiyan':raw,
 'gs':lambda s:'println('+q(s)+')\n',
 'xpr':lambda s:q(s)+'\n',
 'argex':lambda s:q(s)+'\n',
 'arcaflow':lambda s:q(s)+'\n',
}
rows=[
 ('owlexpr','Owlexpr','cms103/owlexpr','true ? 6 * 7 : 0'),
 ('qiushiyan','Q (Qiushiyan)','qiushiyan/qlang','x <- 6; x*7'),
 ('gs','GS','ycl2018/gs','println(6*7)'),
 ('xpr','XPR','xpr-lang/xpr-go','[6,7].map(x => x*7)[0]'),
 ('argex','Argex','argyll-systems/argex','case { 1 in [1]: 6 * 7, 0 }'),
 ('arcaflow','Arcaflow Expressions','arcalot/arcaflow-expressions','6 * 7'),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamai'+n,[],[(a,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
