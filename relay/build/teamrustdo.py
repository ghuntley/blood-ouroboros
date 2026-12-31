from json import dumps
def neko_harsh(s):
 assert s.endswith('\n') and '#{' not in s
 return 'println('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'neko_harsh':neko_harsh}
labels={'neko_harsh':['Neko (harshdoesdev)','harshdoesdev/neko']}
def register(reg):
 reg('neko_harsh','teamrustdo',[],[('println(6*7)','42\n'),('println("Hi")','Hi\n'),('println("a\\nb")','a\nb\n')],'github.com/harshdoesdev/neko')
