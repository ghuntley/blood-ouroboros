from json import dumps
def lumenmorph(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False).replace('#{','\\#{')+')\n'
wrap={'lumenmorph':lumenmorph}
labels={'lumenmorph':['LUMEN (metamorphic)','hunckelarissa/LUMEN']}
def register(reg):
 reg('lumenmorph','python',['-B','/tools/pyilag/run.py'],[('morph counter\n  state value: Number = 6\n  transform "scale"\n    state.value = state.value * 7\n  end\nend\ncounter.run()\nprint(counter.state.value)\n','42\n'),('x = 6\nprint("#{x * 7}")\n','42\n'),(lumenmorph('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/hunckelarissa/LUMEN')
