from json import dumps
def emberlang(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print("" ++ '+dumps(s,ensure_ascii=False)+');\n'
wrap={'emberlang':emberlang}
labels={'emberlang':['Emberlang (ErenYeager1836)','ErenYeager1836/emberlang']}
def register(reg):
 reg('emberlang',"teamrustjr",[],[('let double = fn(n) { n * 2 }; print("v" ++ str_int(double(21)));', 'v42\n'), ('print("" ++ "Hi");', 'Hi\n'), ('print("" ++ "a\\nb");', 'a\nb\n')],'github.com/ErenYeager1836/emberlang')
