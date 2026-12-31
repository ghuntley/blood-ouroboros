def encode(s):
 assert s.endswith('\n')
 text=s[:-1].translate({34:chr(92)+chr(34),92:chr(92)*2,10:chr(92)+"n",13:chr(92)+"r",9:chr(92)+"t"})
 return "print text="+chr(34)+text+chr(34)+chr(10)
wrap={'kql':encode}
labels={'kql':['KQL','Kusto tabular query subset / Python WASI']}
controls=[
 ('range Steps from 1 to 8 step 3\n','1\n4\n7\n'),
 ('let n = 6; range i from 1 to n step 1 | where i % 2 == 0 | extend sq=i*i | summarize total=sum(sq)\n','56\n'),
 ('print banner=strcat("A",toupper("zure")) | project n=strlen(banner), value=banner\n','5\tAZURE\n'),
 ('range x from 2 to 9 step 2 | take 3 | summarize n=count()\n','3\n'),
 (encode("a'\\b\n\tc\n"),"a'\\b\n\tc\n")]
def register(reg):
 reg('kql','python',['-B','/tools/atlas12d/kql.py'],controls,'learn.microsoft.com/en-us/kusto/query/print-operator')
