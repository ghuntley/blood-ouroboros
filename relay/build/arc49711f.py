import json
def source(s):
    return 'On "go", reply "'+s.replace(chr(34),chr(34)*2)+'".\ngo'
wrap={'enguage11':source}
labels={'enguage11':['Enguage','Utterance-driven repertoire creation, reply and arithmetic substitution / Python WASI']}
reject=('unknown', 'unknown utterance')
def register(reg):
    reg('enguage11','python',['-B','/tools/arc49711f/main.py'],[('On "hi", reply "hello".\nhi', 'hello'), ('On "add", reply "{20 + 22}".\nadd', '42'), ('to the phrase hello reply hello to you too.\nhello', 'hello to you too')],'rosettacode.org/wiki/Category:Enguage?oldid=344163')
