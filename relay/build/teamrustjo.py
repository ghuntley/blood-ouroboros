from json import dumps
def turch(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'let out: String = '+dumps(s,ensure_ascii=False)+'\nprint(out)\n'
wrap={'turch':turch}
labels={'turch':['TURCH','enesrameds/turch']}
def register(reg):
 reg('turch',"teamrustjo",[],[('fn twice(n: Int) -> Int { return n * 2 }\nprint(twice(21))', '42\n'), ('let out: String = "Hi"\nprint(out)', 'Hi\n'), ('let out: String = "a\\nb"\nprint(out)', 'a\nb\n')],'github.com/enesrameds/turch')
