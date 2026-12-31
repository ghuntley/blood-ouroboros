from json import dumps
def lavra(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'Para começar:\n    Escrevo '+dumps(s,ensure_ascii=False)+'.\n'
wrap={'lavra':lavra}
labels={'lavra':['Lavra','JoaoHenriqueBarbosa/lavra']}
def register(reg):
 reg('lavra',"teamrustkw",[],[('Para começar:\n    Escrevo 6 vezes 7.', '42\n'), ('Para começar:\n    Escrevo "Hi".', 'Hi\n'), ('Para começar:\n    Escrevo "a\\nb".', 'a\nb\n')],'github.com/JoaoHenriqueBarbosa/lavra')
