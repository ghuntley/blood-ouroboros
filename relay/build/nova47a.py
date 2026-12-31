import json
def block(op,parent,nxt=None,fields=None,**inputs):
 return dict(opcode=op,parent=parent,next=nxt,inputs=inputs,fields=fields or {},shadow=False,topLevel=parent is None)
def scratch_program(body):
 graph={'start':dict(block('event_whenflagclicked',None,'say'),x=0,y=0),**body}
 p=dict(targets=[dict(isStage=True,name='Stage',variables={},blocks={},lists={},broadcasts={},comments={},costumes=[],sounds=[],currentCostume=0,volume=100,layerOrder=0),dict(isStage=False,name='Sprite1',variables={'v':['n',1]},blocks=graph,lists={},broadcasts={},comments={},costumes=[],sounds=[],currentCostume=0,volume=100,layerOrder=1,x=0,y=0,visible=True,direction=90,size=100,rotationStyle='all around',draggable=False)],monitors=[],extensions=[],meta={'semver':'3.0.0','vm':'0.2.0','agent':'WASI'})
 return json.dumps(p,separators=(',',':'))+'\n'
def scratch3(s):
 return scratch_program({'say':block('looks_say','start',MESSAGE=[1,[10,s]])})
wrap={'scratch3':scratch3}
labels={'scratch3':['Scratch','Scratch 3 project.json block subset / CPython WASI']}
def register(reg):
 def result(op,**inputs):
  return scratch_program({'say':block('looks_say','start',MESSAGE=[3,'r',[10,'']]),'r':block(op,'say',**inputs)})
 loop=scratch_program({'say':block('control_repeat','start',TIMES=[1,[6,'3']],SUBSTACK=[2,'inc']),'inc':block('data_changevariableby','say','out',fields={'VARIABLE':['n','v']},VALUE=[1,[4,'2']]),'out':block('looks_say','inc',MESSAGE=[3,[12,'n','v'],[10,'']])})
 reg('scratch3','python',['-B','/tools/nova47a/scratch.py'],[(result('operator_multiply',NUM1=[1,[4,'6']],NUM2=[1,[4,'7']]),'42'),(result('operator_join',STRING1=[1,[10,'abc']],STRING2=[1,[10,'def']]),'abcdef'),(loop,'357'),(scratch3('a"b\n\\c'),'a"b\n\\c')],'github.com/scratchfoundation/scratch-vm/tree/b3266a0cfe5122f20b72ccd738a3dd4dff4fc5a5')
