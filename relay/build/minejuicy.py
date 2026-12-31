from json import dumps
def juicylang(s):
 assert s.endswith('\n') and '\r' not in s
 return '{print('+dumps(s[:-1],ensure_ascii=False)+');}\n'
wrap={'juicylang':juicylang}
labels={'juicylang':['JuicyLang','mahdavipanah/juicylang']}
def register(reg):
 reg('juicylang','python',['-B','/tools/minejuicy/run.py'],[('{print(6 * 7);}','42\n'),('{x := 5; print(x + 7);}','12\n'),(juicylang('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/mahdavipanah/juicylang/tree/1f62847fecfc258e59368421ebfa006c1d301bee')
