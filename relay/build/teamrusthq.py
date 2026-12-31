from json import dumps
def magilingua(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() effects(io) { print('+dumps(s,ensure_ascii=False)+') }\n'
wrap={'magilingua':magilingua}
labels={'magilingua':['Magilingua','magitech-ai/magilingua']}
def register(reg):
 reg('magilingua',"teamrusthq",[],[('fn main() effects(io) { print(f"answer {6*7}") }', 'answer 42\n'), ('fn main() effects(io) { print("Hi") }', 'Hi\n'), ('fn main() effects(io) { print("a\\nb") }', 'a\nb\n')],'github.com/magitech-ai/magilingua')
