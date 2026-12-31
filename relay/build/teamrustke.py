from json import dumps
def zhanlang(s):
 return 'module demo\nfn main() -> String spec { post result.len() >= 0 } { '+dumps(s,ensure_ascii=False)+' }\n'
wrap={'zhanlang':zhanlang}
labels={'zhanlang':['Zhanlang','JunyuZhan/zhanlang']}
def register(reg):
 reg('zhanlang',"teamrustke",[],[('module demo\nfn main() -> String spec { post result.len() >= 0 } { if 6*7 == 42 { "42" } else { "wrong" } }', '42'), ('module demo\nfn main() -> String spec { post result.len() >= 0 } { "Hi" }', 'Hi'), ('module demo\nfn main() -> String spec { post result.len() >= 0 } { "a\\nb" }', 'a\nb')],'github.com/JunyuZhan/zhanlang')
