from json import dumps
def q(s):
 assert s.endswith('\n')
 return dumps(s[:-1],ensure_ascii=False)
def englyra(s):return 'Show '+q(s)+'\n'
def fusionlocks(s):return 'print '+q(s)+'\n'
def gecco(s):
 assert s.endswith('\n')
 return 'print '+dumps(s[:-1],ensure_ascii=True)+'\n'
wrap={'englyra':englyra,'fusionlocks':fusionlocks,'gecco':gecco}
labels={'englyra':['Englyra','renavaraghav/Englyra'],'fusionlocks':['FusionLocks','labadimille/FusionLocks'],'gecco':['GeccoScript','felixxdev777/GeccoScript']}
samples={'englyra':[('Let price be 6\nSet quantity to 7\nShow price times quantity','42\n'),('Repeat 2 times\nSay "hello"\nEnd Repeat','hello\nhello\n')],'fusionlocks':[('let n = 6\nprint n * 7','42\n'),('let n = 1\nwhile n < 3 {\nprint n\nset n = n + 1\n}','1\n2\n')],'gecco':[('def double(n) print n*2 end double(21)','42\n'),('print 6*8','48\n')]}
files={'englyra':'englyrarun','fusionlocks':'fusionrun','gecco':'geccorun'}
def register(reg):
 for id,(label,repo) in labels.items():reg(id,'python',['-B','/tools/pymineeh3/'+files[id]+'.py'],samples[id],'github.com/'+repo)
