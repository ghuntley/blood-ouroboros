import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def emberpy(s):return 'print('+q(s)+');\n'
wrap={'emberpy':emberpy}
samples={'emberpy':[('fn fact(n){if(n<2){return 1;}return n*fact(n-1);}print(fact(6));','720\n'),('let i=0;while(i<4){i=i+1;}if(true){let i=99;print(i);}print(i);','99\n4\n')]}
def glint(s):return 'print('+q(s)+')\n'
wrap['glint']=glint
samples['glint']=[('fn twice(n) { return n*2 } print(twice(21))','42\n'),('for i in range(1,4) { print(i*i) }','1\n4\n9\n')]
labels={'emberpy':['Ember (surender799)','surender799/emberlang'],'glint':['Glint','legendgoat124/glint']}
def register(reg):
 for id,(label,repo) in labels.items():
  fn='glintrun' if id=='glint' else id
  reg(id,'python',['-B','/tools/pymineeh/'+fn+'.py'],samples[id],'github.com/'+repo)
samples['emberpy'].append(('let x=1; x="abc";print(x);','abc\n'))
