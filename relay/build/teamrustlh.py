from json import dumps
def rivet(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'const relay: string = '+dumps(s,ensure_ascii=False)+'\nprint relay\n'
wrap={'rivet':rivet}
labels={'rivet':['Rivet','shresthbhargava/rivet']}
def register(reg):
 reg('rivet',"teamrustlh",[],[('let x: i32 = 6\nif x > 3 { print x * 7 }', '42\n'), ('const relay: string = "Hi"\nprint relay', 'Hi\n'), ('const relay: string = "a\\nb"\nprint relay', 'a\nb\n')],'github.com/shresthbhargava/rivet')
