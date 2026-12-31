from json import dumps
def helixexpr(s):
 return 'join(['+','.join(dumps(t,ensure_ascii=False) for t in s.split('"'))+"""],'"')"""+chr(10)
wrap={'helixexpr':helixexpr}
labels={'helixexpr':['HelixExpr','helixexpr']}
def register(reg):
 reg('helixexpr','teamrustcd',[],[('6*7','42'),('join(["ab","cd"],"-")','ab-cd')],'github.com/wang-q/helixexpr')
