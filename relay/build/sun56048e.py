import re
def flow(*nodes):
 ns='http://schemas.datacontract.org/2004/07/'
 head='<MainWindowViewModel.Raptor_File xmlns="'+ns+'RAPTOR_Avalonia_MVVM.ViewModels" xmlns:i="http://www.w3.org/2001/XMLSchema-instance"><subcharts xmlns:a="'+ns+'raptor"><a:Subchart><a:Start>'
 tail='</a:Start><a:Text>main</a:Text><a:kind>Subchart</a:kind></a:Subchart></subcharts></MainWindowViewModel.Raptor_File>'
 def tag(k,v):return '<'+k+'>'+v+'</'+k+'>'
 def esc(t):return t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
 result='<_name>Oval</_name><_text_str>end</_text_str>'
 kind='Oval'
 for cmd,text in reversed(nodes):
  result='<_Successor i:type="a:'+kind+'">'+result+'</_Successor>'
  kind='Rectangle' if cmd=='assign' else 'Parallelogram'
  meta='<_kind>Assignment</_kind>' if cmd=='assign' else '<_is_input>false</_is_input>'+tag('_new_line','true' if cmd=='line' else 'false')
  result=meta+tag('_text_str',esc(text))+tag('_name',kind)+result
 return head+'<_name xmlns="">Oval</_name><_text_str xmlns="">start</_text_str><_Successor xmlns="" i:type="a:'+kind+'">'+result+'</_Successor>'+tail
def emit(s):
 parts=re.findall(r'[^"\\\x00-\x1f]+|.',s,re.S)
 return flow(('put','+'.join('To_Character('+str(ord(c))+')' if len(c)==1 and (c in '"\\' or ord(c)<32) else '"'+c+'"' for c in parts)))
wrap={'raptor48':emit}
labels={'raptor48':['raptor','RAPTOR Avalonia XML assignment and output flowcharts / CPython WASI']}
tests=[(flow(('assign','x:=6'),('put','x*7')),'42'),(flow(('line','"Hello"'),('put','To_Character(64+1)')),'Hello\nA'),(flow(('assign','n:=2^3'),('put','"N="+n')),'N=8'),(emit('a&<"\n'),'a&<"\n')]
negative=flow(('put','undeclared'))
def register(reg):
 reg('raptor48','python',['-B','/tools/sun56048e.py'],tests,'raptor.martincarlisle.com/docs/AdvancedTopics/Strings/String_Operations.shtml')
