from json import dumps
def fortis(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'main() { print('+dumps(s,ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')+'); }\n'
wrap={'fortis':fortis}
labels={'fortis':['Fortis','fortis-language/fortis']}
def register(reg):
 reg('fortis',"teamrustlm",[],[('main() { n as int = 6 * 7; print("{n}"); }', '42\n'), ('main() { print("Hi"); }', 'Hi\n'), ('main() { print("a\\nb"); }', 'a\nb\n')],'github.com/fortis-language/fortis')
