import json
def say(s):
 assert s.endswith('\n')
 marker=next((c for c in "#!%&+,-.:@^|~" if c not in s),"%:gz/%")
 assert marker not in s
 t=s[:-1].replace(chr(92),marker)
 return 'lockedIn msg = '+json.dumps(t,ensure_ascii=False)+'\nspill(msg.replaceAll("'+marker+'",String.fromCharCode(92)))\n'
wrap={'gzlang':say}
labels={'gzlang':['gzlang','nimeshm05/gz-lang / QuickJS']}
tests=[('chef sq(x) { bet x*x } spill(sq(8))','64\n'),('cook i = 1\nstillCookin (i < 4) { spill(i)\ni++ }','1\n2\n3\n')]
def register(reg):
 reg('gzlang','qjs',['--std','--script','/tools/teamjsmineehl-gzlang.js'],tests,'github.com/nimeshm05/gz-lang/tree/4e7b21d7317e7d27755e25588be179bcc7357134')
