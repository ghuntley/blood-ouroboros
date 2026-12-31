def lubalia(s):
    q="""'"'"""
    parts=s.split('"')
    text='"'+parts.pop()+'"'
    for part in reversed(parts):
        text='("'+part+'" + ('+q+' + '+text+'))'
    return 'return '+text+'\n'
wrap={'lubalia':lubalia}
labels={'lubalia':['Lubalia','CesGalaxy/lubalia 0.0.1']}
def register(reg):
    reg('lubalia','teamrustlubalia',[],[
        ('return 7 * 6\n','42'),
        ('let x = "世界"\nreturn "Hi " + x\n','Hi 世界'),
        (lubalia('hello "world"\na\\b\n'),'hello "world"\na\\b\n')],'github.com/CesGalaxy/lubalia')
