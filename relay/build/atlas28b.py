def ttm(s):
 assert s.endswith('\n')
 text=s[:-1].translate(str.maketrans({c:'@'+c for c in '@<>;#'}))
 return '#<ds;emit;arg>#<ss;emit;arg>##<emit;'+text+'>\n'
wrap={'ttm':ttm}
labels={'ttm':['TTM','Active and passive macro evaluation subset / Python WASI']}
cases={'ttm':[('#<ds;pair;x/y>#<ss;pair;x;y>#<pair;42;7>','42/7'),('#<ds;f;<#<lt;N;2;1;<#<mu;N;#<f;#<su;N;1>>>>>>>#<ss;f;N>#<f;5>','120'),('#<ds;x;<#<mu;6;7>>>##<x> #<x>','#<mu;6;7> 42'),(ttm('a@;<>#b\n'),'a@;<>#b\n')]}
def register(reg):
 reg('ttm','python',['-B','/tools/atlas28b/ttm.py'],cases['ttm'],'en.wikipedia.org/wiki/TTM_(programming_language)')
