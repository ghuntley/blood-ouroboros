import json
def literal(s):
    assert s.isascii() and s.endswith('\n')
    return json.dumps(s[:-1])
def hopper(s):
    return 'program Emit\n{\nuses "/Source/Library/Boards/PiPico"\nHopper()\n{\nWriteLn('+literal(s)+');\n}\n}\n'
def vox(s):return 'println('+literal(s)+');\n'
def turtly(s):return 'output.nl('+literal(s)+');\n'
def srl(s):
    assert '\r' not in s
    # Use absent non-overlapping tokens outside the table alphabet.
    chars=[chr(92),chr(34),chr(10)]
    for prefix in ('~','@','!','%','QZ','ZQW'):
        codes=[prefix+t for t in 'BLN']
        if any(x in s for x in codes):continue
        data=s
        for x,y in zip(chars,codes):data=data.replace(x,y)
        restored=data
        for x,y in zip(chars,codes):restored=restored.replace(y,x)
        if restored==s:break
    else:raise ValueError('no reserved tokens')
    return ('.* _ code '+data+'\n'+codes[0]+' code code '+chr(92)*2+'\n'
            +codes[1]+' code code "'+'\n'+codes[2]+' code io '+r'\n'+'\n')
def dark(s):
    assert s.endswith('\n') and '\r' not in s
    return '+r hell\nr$twist stalker io\nr$twist sign t\nr$twist manipulator m\nm$manufacture lf 0 8 master\nm$set lf 10\nio$stalk\nio$personal\n'+''.join('t$scrawl " '+line+'\nt$scrawl lf\n' for line in s[:-1].split('\n'))+'t$read\nio$echo\nm$kill lf\nr$empty\nr$apocalypse\n'
def vnl(s):
    return 'printf("%s", '+json.dumps(s)+')\n'
wrap={'hopper':hopper,'vox':vox,'turtly':turtly,'srlpp':srl,'dark':dark,'vnl':vnl}
labels={
'hopper':['Hopper','Hopper PiPico entry point, scalar declarations, conditionals and serial output subset / CPython WASI'],
'vox':['Vox','Vox locals, ternaries, predecrement and weak string concatenation subset / CPython WASI'],
'turtly':['Turtly','Turtly functions with optional arguments and console output subset / CPython WASI'],
'srlpp':['SRL++','String Replacement Language++ register banks, regex and pointer jumps / CPython WASI'],
'dark':['Dark','Dark HELL, STALKER, SIGN and master manipulator subset / CPython WASI'],
'vnl':['VNL','VNL variables, brace-delimited loops, formatted output subset / CPython WASI']}
def hp(body):return 'program Test\n{\nuses "/Source/Library/Boards/PiPico"\nHopper()\n{\n'+body+'\n}\n}\n'
tests={
'hopper':[(hp('string name = "Ada";\nWriteLn(name + "!");'),'Ada!\n'),(hp('byte x = 6;\nif (x > 3)\n{\nWriteLn("ok");\n}'),'ok\n'),(hp('bool b = false;\nb = !b;\nif (b)\n{\nWriteLn("yes");\n}'),'yes\n')],
'vox':[('local x = 3;\nprintln(--x + " pairs");','2 pairs\n'),('local k = 1;\nprintln(k != 1 ? "many" : "one");','one\n'),('local a;\nprintln(typeof a == "null" ? 8 : 9);','8\n')],
'turtly':[('func join(a,b="!"):\n    return a + b;\nlet x = "hey";\noutput.nl(join(x));','hey!\n'),('func twice(x):\n    return x + x;\noutput.nl(twice(9));','18\n'),('func echo(a,mark="!"):\n    return a + mark;\noutput.nl(echo("go","?"));','go?\n')],
'srlpp':[('.* _ n aba\na n io Z','ZbZ'),('.* _ n xy\n(.)(.) n io '+r'\2-\1','y-x'),('.* _ pointer 3\n.* _ io a\n.* _ io b','b')],
'dark':[('+a hell\na$twist sign s\na$twist stalker i\ni$stalk\ni$personal\ns$scrawl " dear\ns$tear 2\ns$read ~\ns$read\ni$echo\ni$echo\na$empty\na$apocalypse','arar'),('+a hell\na$twist manipulator m\na$twist stalker i\ni$stalk\nm$manufacture x 0 8 master\nm$set x 64\nm$add x x 1\ni$action x\ni$paracusia\nm$kill x\na$empty\na$apocalypse','A')],
'vnl':[('var a, b\na = 3\nb = 4\nvar c = a + b\nprint(c)','7\n'),('a = 3\nwhile a > 0:\n{\n    printf("%d", a)\n    a -= 1\n}','321'),('a = 12\nif a == 12:\n{\nprint(a + 8)\n}','20\n')]}
bad={'hopper':hp('byte x = 300;'),'vox':'println(unknown);','turtly':'output.nl(missing(1));','srlpp':'[ _ io x','dark':'+x hell\nx$spin','vnl':'printf("%d", missing)'}
refs={'hopper':'github.com/sillycowvalley/Hopper','vox':'rosettacode.org/wiki/99_bottles_of_beer#Vox','turtly':'turtly.wisp.uno/','srlpp':'esolangs.org/wiki/SRL%2B%2B','dark':'esolangs.org/wiki/Dark','vnl':'esolangs.org/wiki/VNL'}
def register(reg):
    for k,name in labels.items():
        sample='OK "a" \\ x\n'
        reg(k,'python',['-B','/tools/spire48645a/main.py',k],tests[k]+[(wrap[k](sample),sample)],refs[k])
