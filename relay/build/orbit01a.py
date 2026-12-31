import json
def emit(s):
    return 'process.stdout.write{'+json.dumps(s)+'}\n'
wrap={'earlgrey':emit}
labels={'earlgrey':['Earl Grey','Earl Grey function, arithmetic and string subset / CPython WASI']}
def register(reg):
    reg('earlgrey','python',['-B','/tools/orbit01a.py'],[
      ('triple{x} = x * 3\nprocess.stdout.write{String{triple{[12 + 2]}}}\n','42'),
      ('pair{x, y} = x + ":" + y\nx = "four"\nprocess.stdout.write{pair{x, "two"}}\n','four:two'),
      (emit('Hi "x"\n\\\t'),'Hi "x"\n\\\t')],'github.com/breuleux/earl-grey/tree/c5e70b8dba20176da409301a30d5e564318988f3')
