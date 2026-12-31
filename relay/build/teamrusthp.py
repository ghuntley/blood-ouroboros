from json import dumps
def boli(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'likho '+dumps(s,ensure_ascii=False)+'\n'
wrap={'boli':boli}
labels={'boli':['BOLI','termux-learn-crypto/boli']}
def register(reg):
 reg('boli',"teamrusthp",[],[('guna gun 6 ko 7 se\nlikho gun', '42\n'), ('likho "Hi"', 'Hi\n'), ('likho "a\\nb"', 'a\nb\n')],'github.com/termux-learn-crypto/boli')
