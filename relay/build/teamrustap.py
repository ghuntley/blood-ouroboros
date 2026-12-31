import teamrustp, teamrustr
def tape(s):
 assert s.startswith('!')
 item=str.__new__(teamrustp.Generated,'>*!+'+s[1:]+'!')
 item.target=s.target
 return item
def flip(s):
 body='start(0)\n'+teamrustr.D.join(map(teamrustr.lines,s[:-1].split(teamrustr.D)))
 item=str.__new__(teamrustr.Flip,body+'output("!")\nstop')
 item.target=s.target
 return item
def squirrel(s):
 text=teamrustr.squirrel(s)
 assert text.endswith('print("stop");')
 return text[:-len('print("stop");')].replace(',"!");hex(' ,',">*!+");hex(')+'print("output(\\"!\\")\\nstop");'
wrap={'b_tapemark':tape,'flipscript':flip,'squirrel':squirrel}
teamrustp.encoders['b_tapemark']=teamrustp.nyb
labels={'b_tapemark':['B-tapemark','Ouroboros Rust']}
def register(reg):
 reg('b_tapemark','teamrustap',['b_tapemark'],[('>*!+4A11!','!4A11'),('!B"A"Q<','QB')],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/b_tapemark')
