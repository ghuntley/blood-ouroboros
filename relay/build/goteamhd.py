from goteaml import line
def odddoctor(s):
 t=line(s)
 assert '~Q7od~' not in t and not t.endswith(chr(92))
 return 'use fmt\nuse strings\nfn main() { fmt.println(strings.replace("'+t.replace('"','~Q7od~')+'","~Q7od~",strings.substring("a\\"b",2,3))) }\n'
wrap={'odddoctor':odddoctor}
labels={'odddoctor':['odd-doctor','838288383838383/odd-doctor']}
def register(reg):
 reg('odddoctor','goteamhdodddoctor',[],[('use fmt\nfn main() { fmt.println(6*7) }','42\n'),('use fmt\nuse strings\nfn main() { fmt.println(strings.toUpper("hello")) }','HELLO\n'),(odddoctor('a"b\nc\n'),'a"b\nc\n')],'github.com/838288383838383/odd-doctor')
