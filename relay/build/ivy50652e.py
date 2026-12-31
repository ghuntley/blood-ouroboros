def hilog52(s):
 return ":- hilog send.\nsend(X) :- write(X).\n:- F=send, F('"+s.replace('\\','\\\\').replace("'","''").replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')+"').\n"
wrap={'hilog52':hilog52}
labels={'hilog52':['HiLog','XSB unary higher-order predicates, unification and write / CPython WASI']}
controls=[(hilog52("can't\n"),"can't\n"),(":- hilog twice.\ntwice(X) :- write(X),write(X).\n:- G=twice,G(hi).","hihi"),(":- hilog run.\nrun(F) :- F('abc').\n:- run(write).","abc"),(":- A='foo',B=A,write(B).","foo")]
negative=':- F(absent).'
def register(reg):reg('hilog52','python',['-B','/tools/ivy50652e/run.py'],controls,'xsb.sourceforge.net/manual1/manual1.pdf')
