def eunoia(s):
 assert s.endswith('\n') and '"' not in s
 return 'speak "'+s[:-1]+'"\n'
def shellbee(s):
 assert s.endswith('\n')
 body=s[:-1].encode('unicode_escape').decode('ascii').replace("'",r'\x27').replace('"',r'\x22')
 return "be out = '"+body+"'\nDisplay(out)\n"
wrap={'eunoia':eunoia}
labels={'eunoia':['Eunoia','spidychoipro/eunoia']}
def register(reg):
 reg('eunoia','python',['-B','/tools/mineeuno/run.py'],[('let lights be seven\nwhisper lights times six\n','42\n'),('let n be two and three\nwhisper n\n','5\n'),(eunoia('Hi π\\a\nworld\n'),'Hi π\\a\nworld\n')],'github.com/spidychoipro/eunoia/tree/06a296a57e80dfefc23f6c5c14df44992a72801d')
