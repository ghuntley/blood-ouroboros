import re
def proof52(s):
 return '(->'+re.sub(r'[(){}\\]',lambda m:"{'"+m[0]+"'}",s)+')\n'
wrap={'proof52':proof52}
labels={'proof52':['Proof','Original Proof empty-input rewrite and expression evaluator / CPython WASI']}
controls=[('(+foo+->cat)(->{foo}{foo})','catcat'),('(+a+->17)(+b+->{a}x)(->{b}{a})','17x17'),("(->{(2+3)*4})","20"),(proof52('one(foo){x}\\\n'),'one(foo){x}\\\n')]
negative='(->{missing})'
def register(reg):reg('proof52','python',['-B','/tools/spire48652f/run.py'],controls,'esolangs.org/wiki/Proof')
