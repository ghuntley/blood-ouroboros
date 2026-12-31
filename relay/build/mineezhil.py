from json import dumps
def ezhil(s):
 assert s.endswith('\n')
 return 'பதிப்பி '+dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'ezhil':ezhil}
labels={'ezhil':['எழில்','Ezhil 0.99 / Open-Tamil 1.1']}
def register(reg):
 reg('ezhil','python',['-B','/tools/mineezhil/run.py'],[('பதிப்பி 6 * 7\n','42\n'),('பெயர் = "வணக்கம்"\nபதிப்பி பெயர்\n','வணக்கம்\n'),(ezhil('a"b\\q\nπ\n'),'a"b\\q\nπ\n')],'github.com/Ezhil-Language-Foundation/Ezhil-Lang')
