from json import dumps
def dapcode(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fungsi utama() {\ncetak('+dumps(s,ensure_ascii=False).replace('{','\\{')+')\n}\n'
wrap={'dapcode':dapcode}
labels={'dapcode':['DapCode','codedaffa/dapcode-lang']}
def register(reg):
 reg('dapcode',"teamrustlv",[],[('fungsi utama() {\nx := 6\ncetak(x * 7)\n}', '42\n'), ('fungsi utama() {\ncetak("Hi")\n}', 'Hi\n'), ('fungsi utama() {\ncetak("a\\nb")\n}', 'a\nb\n')],'github.com/codedaffa/dapcode-lang')
