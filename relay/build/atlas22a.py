def chair(s):
    parts=s.split('"')
    return 'Construct woolchair text\n' + ''.join('Value "'+part+'"\n'+('Add "\n' if i<len(parts)-1 else '')+'Read\n' for i,part in enumerate(parts))
wrap={'chair':chair}
labels={'chair':['Chair','Independent Chair interpreter / CPython WASI']}
controls=[
('Construct chair six\nValue 6\nConstruct chair prod\nValue 7\nDeconstruct six\nMult six\nRead\nReconstruct six\nSit six\nRead\n','426'),
('Construct woolchair w\nValue "abcdef"\nAdd 2\nSub 1\nMult 2\nRead\n','cdecde'),
('Construct chair n\nValue 3\nWhile n\nRead\nSub 1\nRoutine end\nRock\nCheck n\nValue 42\nRead\nRoutine end\n','32142'),
(chair('hello "there"\nline\\2\n'),'hello "there"\nline\\2\n')]
def register(reg):
    reg('chair','python',['-B','/tools/atlas22a/chair.py'],controls,'esolangs.org/w/index.php?title=Chair&oldid=205451')
