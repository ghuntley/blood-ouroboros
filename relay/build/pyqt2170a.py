import json
def q(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def quillrun(s): return 'print('+q(s)+')\n'
def speakcode(s): return 'Speak '+q(s)+'.\n'
def elanguage(s):return 'say '+q(s)+'\n'
def sanlang(s):
 assert s.endswith('\n')
 return 'stdout('+''' + '"' + '''.join('"'+p+'"' for p in s[:-1].split('"'))+')\n'
wrap={'quillrun':quillrun,'speakcode':speakcode,'elanguage':elanguage,'sanlang':sanlang}
labels={'quillrun':['Quill (riadworks)','riadworks/quill-lang'],'speakcode':['SpeakCode','krisvasoya/SpeakCode'],'elanguage':['E (DYNAMO99X)','DYNAMO99X/the-e-language'],'sanlang':['San','san-1207/san']}
def register(reg):
 for n,a,b in [('quillrun','print(6 * 7)','pull add(a, b):\n    return a + b\nprint(add(8, 9))'),('speakcode','Speak 35 plus 7.','Remember 8 as x.\nSpeak x plus 9.'),('elanguage','say 6 * 7','let x be 8\nsay x + 9'),('sanlang','stdout(6 * 7)','stdout(8 + 9)')]:
  f=n+'/run' if n in ['elanguage','sanlang'] else n
  t='a"b\nc\\d\n'
  reg(n,'python',['-B','/tools/pyqt2170a/'+f+'.py'],[(a+'\n','42\n'),(b+'\n','17\n'),(wrap[n](t),t)],'github.com/'+labels[n][1])

def compact_quill(s):
 assert s.endswith('\n') and '~Qt' not in s
 data=s[:-1]
 changes=[]
 for c in [64,16,4,1]:
  t='\\'*c
  if t not in data:continue
  marker='~Qt'+str(c)+'_'
  data=data.replace(t,marker)
  changes.append((marker,'\\'*(2*c)))
 expr=json.dumps(data,ensure_ascii=False)
 for code,repl in changes:
  expr='regex_replace("'+code+'",'+expr+','+json.dumps(repl)+')'
 return 'print('+expr+')\n'
wrap['quillrun']=compact_quill
