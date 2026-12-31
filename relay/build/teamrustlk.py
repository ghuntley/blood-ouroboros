def graphol(s):
    assert s.endswith('\n')
    return 'stdout "console"\necho "'+s[:-1].replace('\\','\\\\').replace('"','\\"')+'"\n'
wrap={'graphol':graphol}
labels={'graphol':['Graphol','graphol-lang/graphol']}
def register(reg):
    reg('graphol','teamrustlk',[],[
      ('i 6\ni * 7\necho i','42\n'),
      (graphol('Hi\n'),'Hi\n'),
      (graphol('a\nb\n'),'a\nb\n')
    ],'github.com/graphol-lang/graphol')
