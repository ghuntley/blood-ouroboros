import json
def sparkmobile(s):
 assert s.endswith('\n')
 text=s[:-1]
 actions=[]
 for n in (4096,512,64,8):
  key='!M'+str(n)+'!'
  run=chr(92)*n
  if key in text or text.count(run)<2:continue
  shorter=text.replace(run,key)
  if shorter.replace(key,run)!=text:continue
  text=shorter
  actions.append('  set payload to replace(payload, '+json.dumps(key)+', '+json.dumps(run)+')\n')
 return 'app "Alpha"\nvar payload: text = '+json.dumps(text,ensure_ascii=False)+'\non launch:\n'+''.join(reversed(actions))+'  toast "{payload}"\nscreen Main:\n  title "Main"\n'
wrap={'sparkmobile':sparkmobile}
labels={'sparkmobile':['Spark (bowling220)','bowling220/spark-lang / QuickJS']}
tests=[('app "Counter"\nvar count: number = 6\non launch:\n  toast "{count * 7}"\nscreen Main:\n  title "Hi"\n','42\n'),('app "Fruit"\nvar fruit: text = "pear"\nscreen Home:\n  on appear:\n    toast "{upper(fruit)}"\n  title "Fruit"\n','PEAR\n')]
def register(reg):
 reg('sparkmobile','qjs',['--std','--script','/tools/teamjsmineqtd-sparkmobile.js'],tests,'github.com/bowling220/spark-lang/tree/5038b0c64b64c9f00c17259464371f2cf230bc1d')
