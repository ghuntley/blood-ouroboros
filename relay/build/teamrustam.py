from teamrustx import Generated
def emit(c):
 assert 0<ord(c)<128
 return 'ici*'+''.join(':+ici*+' if b=='1' else ':+' for b in bin(ord(c))[3:])+'o'
def quote(s):
 return "'"+s.replace("'","''")+"'"
def sql(item):
 a,b=map(quote,item.target.split('__INSERT_TABLE__'))
 d=quote('__INSERT_TABLE__')
 for c in 'c0123456789abdefX':
  d='replace('+d+','+quote(c)+','+quote(emit(c))+')'
 return ("with recursive t(v,c)as(values(1,'ici*')union all select 2*v,c||':+' from t where v<64 union all select 2*v+1,c||':+ici*+' from t where v<64),s(b,a)as(values(-1,"+a+"),(1,"+b+")union all select b,substr(a,2)from s where length(a)>1) select group_concat(z,'')from(select b,c||'o' z,length(a) k from s join t on unicode(a)=v union all select 0,"+d+",0 order by b,k desc)")
wrap={'one_i':lambda s:Generated(s,emit),'sql':sql}
labels={'one_i':['1 + i','Ouroboros Rust']}
def register(reg):
 reg('one_i','teamrustam',['one_i'],[('i:c*:+:+p','4'),('[ip][icp]i?','-i')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/one_i')
