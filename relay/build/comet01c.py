import json
def workspace(*statements,variables=None):
    for a,b in zip(statements,statements[1:]):a['next']={'block':b}
    program={'blocks':{'languageVersion':0,'blocks':[statements[0]]}}
    if variables:program['variables']=variables
    return json.dumps(program,separators=(',',':'))+'\n'
def block(kind,fields=None,**inputs):
    b={'type':kind}
    if fields:b['fields']=fields
    if inputs:b['inputs']={k:{'block':v} for k,v in inputs.items()}
    return b
def text(s):return block('text',{'TEXT':s})
def number(x):return block('math_number',{'NUM':x})
def display(x):return block('text_print',TEXT=x)
def emit(s):
    assert s.isascii() and s.endswith('\n')
    head,sep,rest=s[:-1].partition('\n')
    pieces=block('text_join',ADD0=text(head+sep),ADD1=text(rest))
    pieces['extraState']={'itemCount':2}
    return workspace(display(pieces))
wrap={'blockly':emit}
labels={'blockly':['Blockly','Independent standard block JSON workspace evaluator / CPython WASI']}
var={'VAR':{'id':'x'}}
controls=[
(workspace(display(block('math_arithmetic',{'OP':'MULTIPLY'},A=number(6),B=number(7)))),'42\n'),
(workspace(block('variables_set',var,VALUE=number(2)),block('controls_repeat_ext',TIMES=number(4),DO=block('math_change',var,DELTA=number(3))),display(block('variables_get',var)),variables=[{'name':'total','id':'x'}]),'14\n'),
(workspace(display(block('text_changeCase',{'CASE':'UPPERCASE'},TEXT=block('text_reverse',TEXT=text('red'))))),'DER\n'),
(workspace(display(block('logic_ternary',IF=block('logic_compare',{'OP':'GT'},A=number(1),B=number(2)),THEN=text('yes'),ELSE=text('no')))),'no\n'),
(emit('hello\n"world"\\n\n'),'hello\n"world"\\n\n')]
def register(reg):
    reg('blockly','python',['-B','/tools/comet01c.py'],controls,'github.com/raspberrypifoundation/blockly/tree/1c280d10cc1dcad7d50a1678211871058d4e9cfb')
