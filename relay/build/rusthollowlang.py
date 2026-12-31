import json

def hollowlang(s):
 return 'return '+json.dumps(s, ensure_ascii=False).replace('$',chr(92)+'$')+'\n'

wrap={'hollowlang':hollowlang}
labels={'hollowlang':['HollowScript','projecthollow/hollowscript']}
def register(reg):
 reg('hollowlang','rusthollowlang',[],[
 ('return "${6 * 7}"\n','42'),
 ('fn twice(n: Int): Int { return n * 2 }\nreturn "result ${twice(9)}"\n','result 18'),
 (hollowlang('a"b\\c\n${3+4} 世界\n'),'a"b\\c\n${3+4} 世界\n')
 ],'github.com/projecthollow/hollowscript')
