from json import dumps
def malakh(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'Main -> { out '+dumps(s,ensure_ascii=False)+' }\n'
wrap={'malakh':malakh}
labels={'malakh':['Malakh','LordHavelockVetinari/malakh']}
def register(reg):
 reg('malakh',"teamrusthb",[],[('Main -> { out [Cat "4" "2"] }', '42\n'), ('Main -> { out "Hi" }', 'Hi\n'), ('Main -> { out "a\\nb" }', 'a\nb\n')],'github.com/LordHavelockVetinari/malakh')
