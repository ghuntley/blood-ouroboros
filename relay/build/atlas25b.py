"""ASTLang tree with an explicit empty end delimiter."""
import json
def emit(s):
    return 'FuncCall(Function=Print(Contents=String('+json.dumps(s,ensure_ascii=True)+'),End=String("")))\n'
wrap={'astlang':emit}
labels={'astlang':['ASTLang','Local ASTLang tree evaluator / CPython WASI']}
def register(reg):
    reg('astlang','python',['-B','/tools/atlas25b/run.py'],[
      ('Module(Assignment(Name="xs",Val=ListAssignment(Integer(11),Integer(31))),FuncCall(Print(FuncCall(Sum(Var=Variable("xs"))))))','42\n'),
      ('Module(Assignment("a",ListAssignment(String("red"),String("green"))),FuncCall(Print(ListCall(Name="a",Index=Integer(1)))))','green\n'),
      ('FuncCall(Function=Print(Contents=FuncCall(Len(Var=String("seven")))))','5\n'),
      (emit('H\\I\t"\n'),'H\\I\t"\n')],'esolangs.org/wiki/ASTLang')
