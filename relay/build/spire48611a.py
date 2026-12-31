def source(s):
    q=s.replace('\\','\\\\').replace("'",r"\'").replace('"',r'\x22').replace('\n',r'\n')
    return "10 Start\n20 Newcom Show\n30 Edit Show\n31 document.write('"+q+"');\n40 Show\n50 End\n"
wrap={'tweaks11':source}
labels={'tweaks11':['Tweak','Line-numbered command builder with JS expression subset / Python WASI']}
reject=('10 Delcom End','protected command')
def register(reg):
    reg('tweaks11','python',['-B','/tools/spire48611a/main.py'],[
      ("10 Start\n20 Newcom Print\n30 Edit Print\n31 var x\n32 x = <input2>\n33 document.write(x + '!');\n40 print hi\n50 End",'hi!'),
      ("10 Newcom foo\n20 Edit foo\n21 document.write(2+3);\n30 foo\n40 Goto 60\n50 foo\n60 Delcom foo\n70 End",'5'),
      (source("Hi'\"\n"),"Hi'\"\n")],'esolangs.org/w/index.php?title=Tweak&oldid=73831')
