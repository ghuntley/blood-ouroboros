import sun56035a as core
keys=('beetsun35',)
wrap={k:core.builders[k] for k in keys}
labels={k:core.names[k] for k in keys}
def register(reg):core.register_stage(reg,keys)
