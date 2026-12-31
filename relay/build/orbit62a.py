import re
def everyone(s):
 return ' '.join('bf "[-]'+'+'*ord(t)+'.":' if t in ('"','\n','\r') else 'stack "'+t+'": print -76:' for t in re.split('(["\n\r])',s) if t)+'\n'
wrap={'everyonelang':everyone}
labels={'everyonelang':['Everyonelang','Original stack, grid, loops and bf subset / WASI Python']}
def register(reg):
 reg('everyonelang','python',['-B','/tools/orbit62a/run.py'],[
 ('stack 6: stack 7: *: 🦌:','42'),
 ('put 35 2 7: get 2 7: Deka: -: print -76:','25'),
 ('clare i: 4 i 0 3 1: var-to-stack i: 🦌: 5:','0123'),
 ('bf "++++++++[>++++++++<-]>+.": stack "bc": print -76:','Abc'),
 (everyone('a:"b\nC\n'),'a:"b\nC\n')],'esolangs.org/wiki/Everyonelang')
