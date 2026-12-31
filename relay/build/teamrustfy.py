from json import dumps
def aardvark(s):
 return 'async main() { print '+dumps(s,ensure_ascii=False)+' }\n'
wrap={'aardvark':aardvark}
labels={'aardvark':['Aardvark','LordHavelockVetinari/aardvark']}
def register(reg):
 reg('aardvark',"teamrustfy",[],[('async task() { print "42" }\nasync main() { await task() }', '42'), ('async main() { print "Hi" }', 'Hi'), ('async main() { print "a\\nb" }', 'a\nb')],'github.com/LordHavelockVetinari/aardvark')
