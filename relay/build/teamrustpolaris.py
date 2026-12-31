from json import dumps
def polaris(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'polaris':polaris}
labels={'polaris':['Polaris','khasu329/polaris-lang 0.4.0']}
def register(reg):
 reg('polaris','teamrustpolaris',[],[('print(6 * 7)\n','42\n'),('x: int = 4\nif x > 2 { print(x + 9) }\n','13\n'),(polaris('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/khasu329/polaris-lang')
