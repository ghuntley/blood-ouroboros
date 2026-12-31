import json
def pebblepy(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '\t' not in s
 return 'say '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'pebblepy':pebblepy}
labels={'pebblepy':['Pebble (Rasa8877)','Rasa8877/Pebble-lang']}
def register(reg):
 reg('pebblepy','python',['-B','/tools/pymmp6/run.py'],[('go n in {1, 2, 3}:\n  say n * n\n','1\n4\n9\n'),('say 6 * 7','42\n'),(pebblepy('a"b\n'),'a"b\n')],'github.com/Rasa8877/Pebble-lang')
