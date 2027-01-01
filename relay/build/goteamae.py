from goteaml import line
from goteamw import raw
def harmony(s):
 assert '"' not in s and '\\' not in s
 return 'print("'+s+'")'
def tayexpr(s):
 assert "'" not in s
 return "'"+s+"'"
wrap={
 'harmony':harmony,
 'tayexpr':tayexpr,
 'alchemist':lambda s:'_->Out_'+raw(s)+'\n',
}
rows=[
 ('harmony','Harmony Lang','table-harmony/HarmonyLang',('print(6*7)','42')),
 ('tayexpr','Expression Language (Thomas Tay)','thomastay/expression-language',("5 * 10 == 50 ? 'hello' : 'world'",'hello')),
 ('alchemist','Alchemist','deanveloper/alchemist',('x->Out_"abc"!x','abc\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:
  t='seven\n' if n=='alchemist' else 'abc'
  reg(n,'goteamae'+n,[],[a,(wrap[n](t),t)],'github.com/'+url)
def basic(s):
 assert '\n' not in s and '\\' not in s
 parts=[]
 for seg in s.split('"'):
  if parts:parts.append('chr(34)')
  for i in range(0,len(seg),1000000):parts.append('"'+seg[i:i+1000000]+'"')
 if not parts:parts.append('""')
 return 'PRINT '+'+'.join(parts)
def sql(item):
 from teamrustam import emit,quote
 D='__INSERT_TABLE__'
 # Stream each flank separately in byte order. Avoid a large sorter, and
 # iterate integer positions over BLOBs instead of copying shrinking suffixes.
 a,b=item.target.split(D)
 d=quote(D)
 for c in 'c0123456789abdefX':d='replace('+d+','+quote(c)+",cast(x'"+emit(c).encode().hex()+"' as text))"
 def part(t):
  if not t:return "select ''"
  return "select group_concat((select c from t where v=unicode(substr(x'"+t.encode().hex()+"',i,1)))||'o','')from(with recursive n(i)as(values(1)union all select i- -1 from n where i<"+str(len(t))+")select i from n)"
 return "with recursive t(v,c)as materialized(values(1,'ici*')union all select 2*v,c||char(58,43) from t where v<64 union all select 2*v- -1,c||char(58,43)||'ici*'||char(43) from t where v<64) "+part(a)+" union all select "+d+" union all "+part(b)+"\n"
wrap.update({'basic':basic,'sql':sql})
