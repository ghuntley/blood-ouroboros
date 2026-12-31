def almlang(s):
 assert s.endswith("\n") and "\x27" not in s
 return "fn main() -> str { return '" + s[:-1] + "'; }\n"
wrap={'almlang':almlang}
labels={'almlang':['AlmLang','Mishail228/AlmLang']}
def register(reg):
 reg('almlang',"teamrustly",[],[('fn main() -> int { return 6 * 7; }', '42\n'), ('fn main() -> str { return "Hi"; }', 'Hi\n'), ('fn main() -> str { return "a\nb"; }', 'a\nb\n')],'github.com/Mishail228/AlmLang')
