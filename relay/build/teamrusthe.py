from json import dumps
def hedgehog(s):
 assert s.endswith('\n')
 s=s[:-1]
 return '~> '+dumps(s,ensure_ascii=False)+'\n'
wrap={'hedgehog':hedgehog}
labels={'hedgehog':['Hedgehog','rxxuzi/hedgehog']}
def register(reg):
 reg('hedgehog',"teamrusthe",[],[('~> .* 6 7', '42\n'), ('~> "Hi"', 'Hi\n'), ('~> "a\\nb"', 'a\nb\n')],'github.com/rxxuzi/hedgehog')
