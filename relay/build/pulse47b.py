import json
def speechprog(s):
 return 'On "Greeting", reply with '+json.dumps(s,ensure_ascii=False)+'\n> Greeting\n'
wrap={'speechprog':speechprog}
labels={'speechprog':['SpeechProg','Independent SpeechProg subset / CPython WASI']}
def register(reg):
 reg('speechprog','python',['-B','/tools/pulse47b/run.py'],[('On "Double X":\n Set Y to the evaluation of X multiplied by 2\n Reply with Y\n> Double 17', '34'), ('On "Count":\n Set X to 1\n Loop from this until the end\n Reply with X then a space\n Set X to the evaluation of X plus 1\n If X is 4, then stop the loop\n> Count', '1 2 3 ')],'esolangs.org/w/index.php?title=SpeechProg&oldid=152783')
