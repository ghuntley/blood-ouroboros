from json import dumps
def sutra(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'sutra main -> print('+dumps(s,ensure_ascii=False)+'); '
wrap={'sutra':sutra}
labels={'sutra':['Sūtra','sk-chandra/sanskrit-lang']}
def register(reg):
 reg('sutra',"teamrustlr",[],[('sutra mul(?x) -> ?x * 7; sutra main -> print(mul(6));', '42\n'), ('sutra main -> print("Hi");', 'Hi\n'), ('sutra main -> print("a\\nb");', 'a\nb\n')],'github.com/sk-chandra/sanskrit-lang')
