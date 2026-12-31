import sky58035a as core
keys=('ixsky35', 'baresky35', 'worldsky35')
wrap={k:core.builders[k] for k in keys}
labels={k:(core.records[k][0],core.records[k][1]+' / CPython WASI') for k in keys}
def register(reg):core.register_stage(reg,keys)
