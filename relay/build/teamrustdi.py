from json import dumps
def panproto(s):
 return dumps({'App':[{'Lam':['x',{'Var':'x'}]},{'Lit':{'Str':s}}]}, ensure_ascii=False,separators=(',',':'))+'\n'
wrap={'panproto':panproto}
labels={'panproto':['Panproto Expr','panproto-expr']}
def register(reg):
 reg('panproto','teamrustdi',[],[('{"Builtin":["Mul",[{"Lit":{"Int":6}},{"Lit":{"Int":7}}]]}','{"Int":42}'),('{"Builtin":["Concat",[{"Lit":{"Str":"Hello"}},{"Lit":{"Str":"!"}}]]}','Hello!'),('{"App":[{"Lam":["x",{"Var":"x"}]},{"Lit":{"Str":"Hi"}}]}','Hi')],'github.com/panproto/panproto')
