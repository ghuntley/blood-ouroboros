import json
def iflang(s):
 assert s.isascii() and s.endswith('\n')
 return 'fn send(x) = x; '+json.dumps(s[:-1],ensure_ascii=False)+' |> send\n'
wrap={'iflang':iflang}
labels={'iflang':['IF Lang','if_lang 0.1.4']}
def register(reg):
 reg('iflang','teamrustiflang',[],[('fn mul(x,y) = x * y; 6 |> mul(7)', '42\n'), ('fn add(x,y) = x + y; 2 |> add(3) |> add(4)', '9\n'), ('fn text(x) = x; "ok" |> text','ok\n')],'github.com/KKould/if-lang')
