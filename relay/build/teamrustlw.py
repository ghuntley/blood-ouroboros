def yuilang(s):
 assert s.endswith("\n") and '"""' not in s and "\r" not in s
 return 'fn main() uses io {\nprint("""\n'+s+'""")\n}\n'
wrap={'yuilang':yuilang}
labels={'yuilang':['YuiLang','suzunayui/YuiLang']}
def register(reg):
 reg('yuilang',"teamrustlw",[],[('fn main() uses io {\nlet n = 6\nprint("{n*7}")\n}', '42\n'), ('fn main() uses io {\nprint("Hi")\n}', 'Hi\n'), ('fn main() uses io {\nprint("a\\nb")\n}', 'a\nb\n')],'github.com/suzunayui/YuiLang')
