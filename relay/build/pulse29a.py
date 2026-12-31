import json
def encode(s):
    return 'Start program with version 2,1,5.\nOutput '+json.dumps(s,ensure_ascii=False)+'.\nKill program.\n'
wrap={'humanwords':encode}
labels={'humanwords':['Human Words','Local imperative evaluator / CPython WASI']}
prefix='Start program with version 2,1,5.\n'
tests=[(prefix+'Define a variable A and set its type to int.\nSet A\'s value to 5 times 4.\nIf A%2=0 then:\n Output "even".\nElse:\n Output "odd".\nEndif.\nKill program.','even'),(prefix+'Define a variable x, set its type to int and initalize it to 1.\nRepeat 3 times:\nSet x\'s value to x plus 2.\nOutput the value of x.\nEndcycle.\nKill program.','357'),(encode('"test"\n'),'"test"\n')]
def register(reg):reg('humanwords','python',['-B','/tools/pulse29a/main.py'],tests,'esolangs.org/w/index.php?title=Human_Words&oldid=125876')
