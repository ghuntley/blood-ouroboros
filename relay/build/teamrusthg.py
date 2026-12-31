from json import dumps
def sunny(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'sunny':sunny}
labels={'sunny':['Sunny Lang','AdaaWu/sunny-lang']}
def register(reg):
 reg('sunny',"teamrusthg",[],[('lit x = 6\nprint(x * 7)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/AdaaWu/sunny-lang')
