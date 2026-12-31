from xml.sax.saxutils import escape
def table(d):return d
P='<definitions xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:tns="urn:example" targetNamespace="urn:example"><message id="M" name="Result"/><process id="P" isExecutable="true">'
def literal(s):
 assert s.isascii()
 subs=s.split("'")
 return "concat('', "+(', "'+chr(39)+'", ').join("'"+escape(q)+"'" for q in subs)+")"
def message(k,s):
 return '<endEvent id="'+k+'"><dataInput id="V'+k+'"/><dataInputAssociation><targetRef>V'+k+'</targetRef><transformation>'+literal(s)+'</transformation></dataInputAssociation><inputSet><dataInputRefs>V'+k+'</dataInputRefs></inputSet><messageEventDefinition messageRef="tns:M"/></endEvent>'
def flow(i,a,b,test=None):
 t='<sequenceFlow id="'+i+'" sourceRef="'+a+'" targetRef="'+b+'"'
 return t+'/>' if test is None else t+'><conditionExpression xsi:type="tFormalExpression">'+escape(test)+'</conditionExpression></sequenceFlow>'
def script(s,t,test):
 return P+'<startEvent id="S"/><exclusiveGateway id="G" default="D"/>'+message('A',s)+message('B',t)+flow('I','S','G')+flow('T','G','A',test)+flow('D','G','B')+'</process></definitions>\n'
def emit(s):return script(s,'empty','6 > 2')
wrap={'bpmn15':emit}
prior={}
labels={'bpmn15':['BPMN','Executable process with exclusive gateways and message end events / C WASI']}
def register(reg):
 reg('bpmn15','sky58015d',[],[(script("A","B","2 < 1"),'B'),(script("<tag>","!","12 = 12"),'<tag>'),(script("it's ok","?","-1 < 0"),"it's ok"),(P+'<startEvent id="Here"/>'+message("Done","GO")+flow("Q","Here","Done")+'</process></definitions>','GO')],'www.omg.org/spec/BPMN/2.0.2')
