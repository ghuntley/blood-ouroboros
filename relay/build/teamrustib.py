from json import dumps
def fuse(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main() { println('+dumps(s,ensure_ascii=False).replace('$',r'\$')+'); }\n'
wrap={'fuse':fuse}
labels={'fuse':['Fuse','44tl/fuse']}
def register(reg):
 reg('fuse',"teamrustib",[],[('fn main() { let result = 6 * 7; println("Answer ${result}"); }', 'Answer 42\n'), ('fn main() { println("Hi"); }', 'Hi\n'), ('fn main() { println("a\\nb"); }', 'a\nb\n')],'github.com/44tl/fuse')
