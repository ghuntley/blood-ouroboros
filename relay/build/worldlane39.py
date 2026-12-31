def catholicon(s):
    assert s.endswith('\n')
    parts=[]
    for idx,part in enumerate(s[:-1].split('"')):
        if idx: parts.append('?"')
        if part: parts.append('"'+part+'"')
    if len(parts)<2: parts=['""',*parts] if parts else ['""','""']
    while len(parts)>1:
        parts=['Ȧ'+parts[j]+parts[j+1] for j in range(0,len(parts)-1,2)]+(parts[-1:] if len(parts)%2 else [])
    return parts[0]+'\n'
wrap={'catholicon':catholicon}
labels={'catholicon':['Catholicon','Local Python scalar subset of okx-code/Catholicon']}
def register(reg):
    reg('catholicon','python',['-B','/tools/worldlane39/run.py'],[
      ('*6 7','42\n'),('-3 12','9\n'),('+²5E','35\n'),('Ȧḟ"hi"?！','HI！\n'),
      (catholicon('a"b\\c\nπ\n'),'a"b\\c\nπ\n')],'github.com/okx-code/Catholicon/tree/880476aa99fd827af0776acbc3cf288943e8fb4d')
