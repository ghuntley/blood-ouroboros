import json
def shortpl(s):
 assert s.endswith('\n')
 return 'main = '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'shortpl':shortpl}
labels={'shortpl':['Short Programming Language (WithSJ)','WithSJ/SPL']}
def register(reg):
 reg('shortpl','rustqtv',[],[('main = text.from_i64 + 35 7','42\n'),('main = text.concat "SPL " text.from_i64 5','SPL 5\n'),('main = text.from_i64 text.len "hello"','5\n')],'github.com/WithSJ/SPL')
