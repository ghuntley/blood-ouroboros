import json
def mcfunction(s):
 assert s.endswith('\n')
 return 'tellraw @a '+json.dumps({'rawtext':[{'text':s[:-1]}]},separators=(',',':'))+'\n'
wrap={'mcfunction':mcfunction}
labels={'mcfunction':['mcfunction','Independent Bedrock function command subset / QuickJS']}
base='scoreboard objectives add n dummy\nscoreboard players set a n 6\nscoreboard players set b n 7\n'
show='tellraw @a {"rawtext":[{"text":"value="},{"score":{"name":"a","objective":"n"}}]}\n'
def register(reg):
 reg('mcfunction','qjs',['--std','--script','/tools/orbit13b.js'],[
 (base+'scoreboard players operation a n *= b n\n'+show,'value=42\n'),
 (base+'execute if score a n matches 2..6 run scoreboard players add a n 4\nexecute unless score a n > b n run '+show+show,'value=10\n'),
 (base+'scoreboard players operation a n >< b n\n'+show+show.replace('"a"','"b"'),'value=7\nvalue=6\n'),
 (base+'scoreboard players remove a n 8\nexecute if score a n matches ..-1 run '+show,'value=-2\n'),
 (mcfunction('Text\\test\n"quoted"\n'),'Text\\test\n"quoted"\n')],'learn.microsoft.com/en-us/minecraft/creator/documents/functionsintroduction')
bad=[b'foo',b'execute if score b n matches .. run bad',b'tellraw @a {"text":42}',b'scoreboard players add n o z']
