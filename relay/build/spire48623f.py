import json
def span(color,text):
 return '<span style="background:#'+color+';">'+text.replace('&','&amp;').replace('<','&lt;')+'</span>'
def call(name,arg):return span('0000FF',name)+span('FF00FF',arg)
def define(name,val):return span('0000FF',name)+span('00FFFF',val)
def encode(s):return call('print',json.dumps(s))+'\n'
wrap={'background':encode}
labels={'background':['Background','Background color-span expressions and variables / CPython WASI']}
controls=[(define('a','3')+call('print','a^2+1'),'10'),(define('thing','"Test"')+call('print','thing'),'Test'),(call('print','sqrt(25)'),'5'),(encode('a"\n<&lt;'),'a"\n<&lt;')]
def register(reg):reg('background','python',['-B','/tools/spire48623f.py'],controls,'esolangs.org/w/index.php?title=Background&oldid=208429')
