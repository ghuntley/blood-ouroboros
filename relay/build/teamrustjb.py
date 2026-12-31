from json import dumps
def mandailang(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'tuliskon '+dumps(s,ensure_ascii=False)+'\n'
wrap={'mandailang':mandailang}
labels={'mandailang':['MandaiLang','mandailang/mandailang']}
def register(reg):
 reg('mandailang',"teamrustjb",[],[('baen n = 6\ntuliskon n * 7', '42\n'), ('tuliskon "Hi"', 'Hi\n'), ('tuliskon "a\\nb"', 'a\nb\n')],'github.com/mandailang/mandailang')
