from json import dumps
def lull(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'val output: String = '+dumps(s,ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')+'\nprint(output)\n'
wrap={'lull':lull}
labels={'lull':['Lull','BayNoob/lull']}
def register(reg):
 reg('lull',"teamrustjs",[],[('val n: Number = 6\nprint("{n * 7}")', '42\n'), ('val output: String = "Hi"\nprint(output)', 'Hi\n'), ('val output: String = "a\\nb"\nprint(output)', 'a\nb\n')],'github.com/BayNoob/lull')
