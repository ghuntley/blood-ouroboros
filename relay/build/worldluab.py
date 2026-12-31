import json
def emit(s):
    return 'import std.Sys\nconstructor() {\n Sys.write('+json.dumps(s,ensure_ascii=False)+')\n}\n'
wrap={'laze':emit}
labels={'laze':['Laze','NightmarePog/Laze']}
def register(reg):
    reg('laze','lua',['/tools/worldluab/laze.lua'],[('import std.Sys\nconstructor() {\n mut x: int = 6\n Sys.print(x * 7)\n}\n','42\n'),('import std.Sys\nconstructor() {\n Sys.write("Hello")\n}\n','Hello'),(emit('A "b"\\c\n'),'A "b"\\c\n')],'github.com/NightmarePog/Laze')
