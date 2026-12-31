from json import dumps
def vfpl(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'please call println with the argument '+dumps(s,ensure_ascii=False)+' as x. please go to sleep.\n'
wrap={'vfpl':vfpl}
labels={'vfpl':['VFPL','VFPLang/vfpl']}
def register(reg):
 reg('vfpl',"teamrustgx",[],[('please call println with the argument (add 40 to 2) as x. please go to sleep.', '42\n'), ('please call println with the argument "Hi" as x. please go to sleep.', 'Hi\n'), ('please call println with the argument "a\\nb" as x. please go to sleep.', 'a\nb\n')],'github.com/VFPLang/vfpl')
