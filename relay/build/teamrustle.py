from json import dumps
def rustybuggy(s):
 assert s.endswith('\n')
 s=s[:-1]
 return ''+dumps(s,ensure_ascii=False)+'\n'
wrap={'rustybuggy':rustybuggy}
labels={'rustybuggy':['Rusty Buggy Language','letridung07home/Rusty-Buggy-Language']}
def register(reg):
 reg('rustybuggy',"teamrustle",[],[('fn twice(n) = { n * 2 }; twice(21)', '42\n'), ('"Hi"', 'Hi\n'), ('"a\\nb"', 'a\nb\n')],'github.com/letridung07home/Rusty-Buggy-Language')
