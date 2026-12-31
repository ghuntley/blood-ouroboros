def caternary(s):
 assert all(c not in s for c in "[]'")
 return "'"+s+"' DUP DROP\n"
def lang(s):
 assert '}}}' not in s
 return 'fn.print({{{'+s+'}}})'
wrap=dict(caternary=caternary,lang=lang)
labels={'caternary':['Caternary','caternary'],'lang':['Lang','lang-interpreter']}
def register(reg):
 reg('caternary','teamrustbr',['caternary'],[('1 2 SWAP','21'),('["hello world"] CALL','hello world')],'crates.io/crates/caternary')
 reg('lang','teamrustbr',['lang'],[('fn.print(parser.op(6 * 7))','42'),('fn.print(Hi)','Hi')],'github.com/lang-programming/lang-interpreter-rs')
from teamrustbl import ile
wrap['ile']=lambda s:ile(s).rstrip('\n')
