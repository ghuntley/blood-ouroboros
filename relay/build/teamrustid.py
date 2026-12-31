from json import dumps
def kaba(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'def main { debug '+dumps(s,ensure_ascii=False)+'; }\n'
wrap={'kaba':kaba}
labels={'kaba':['Kaba','snaztoz/kaba']}
def register(reg):
 reg('kaba',"teamrustid",[],[('def main { debug 6 * 7; }', '42\n'), ('def main { debug "Hi"; }', 'Hi\n'), ('def main { debug "a\\nb"; }', 'a\nb\n')],'github.com/snaztoz/kaba')
