import json
def kframework(s):
 return 'module GO\n imports STRING\n syntax KItem ::= "start"\n rule start => '+json.dumps(s[:1])+' +String '+json.dumps(s[1:])+'\nendmodule\n'
def kbat(s):
 return '['+json.dumps(s[:1],ensure_ascii=False)+'+'+json.dumps(s[1:],ensure_ascii=False)+']'
def irg(s):
 return 'let msg '+json.dumps(s,ensure_ascii=False)+'\ndisplay #msg\nend'
def oddball(s):
 assert '"' not in s and s.startswith('[')
 return '[]\n|"Z'+s[1:]+'"|s/^Z/[/|'
def bbp(s):
 assert all(c not in s for c in '「」')
 return '[<「'+s+'」> 「drop」]'
def dirst(s):
 chars=dict(zip('-:*?><|!_\t\r\n"','-csuglp edtrnq'.replace(' ','')))
 return 'dss_'+s.translate(str.maketrans({k:'-'+v for k,v in chars.items()})).replace('-d-dINSERT-dTABLE-d-d','__INSERT_TABLE__')+'.txt'
wrap={'kframework37':kframework,'kbat37':kbat,'irg37':irg,'oddball37':oddball,'bbp37':bbp,'dirst37':dirst}
def ks(v,kind='INT'):
 return f'module SUM\n imports {kind}\n syntax KItem ::= "start"\n rule start => {v}\nendmodule'
def eso(title,rev):return 'esolangs.org/w/index.php?title='+title+'&oldid='+str(rev)
data={
'kframework37':('KFramework','K modules with ground rewrites and builtin string and integer operators','kframework.org/exports/K.html',[
(ks('6 *Int 7'),'42'),(ks('4 +Int 8'),'12'),(ks('"hel" +String "lo"','STRING'),'hello'),
('module STEP\n imports INT\n syntax KItem ::= "start" | "step"\n rule start => step\n rule step => 17 -Int 5\nendmodule','12')],ks('1 +String 1')),
'kbat37':('KBAT','Constant monadic trains, dyadic forks and monadic composition',eso('KBAT',194364),[
('[6*7]','42'),('[#["ab"+"cd"]]','4'),('[h[t"test"]]','e'),('[[2+3]*4]','20')],'[6+]'),
'irg37':('Indirect Regular Gobbledegook','BASIC-like lines with scalar and reverse Polish resolver',eso('Indirect_Regular_Gobbledegook',199576),[
('let x 6\ndisplay =#x;7;*\nend','42'),('display ?7;3;>\nend:','1'),('let abc "yes"\ndisplay #abc\nend','yes'),('display =2;3;+;7;*\nend','35')],'display #bad\nend'),
'oddball37':('ODDBALL','Declarative automaton initialization, left extension and regex substitution',eso('ODDBALL',74793),[
('[]\n|"cat"|s/a/o/|','cot'),('[]\n|"cat"|"bob"!|','bobcat'),('[]\n|"abc123"|s/[0-9]+/x/|s/^a/A/|','Abcx')],'[]\n|"a"|Z|'),
'bbp37':('Braces-Brackets-Parentheses-combinator','Bracket reductions over symbols and quoted words',eso('Braces-Brackets-Parentheses-combinator',200065),[
('(<ab>cd)','abcd'),('[<「kept」> 「gone」 x]','keptx'),('{<x> 「y」 z w}','xzyzw'),('[<> a b c]','bc')],'[<x>]'),
'dirst37':('Dirst','Text script declarations, string transformations and console IO',eso('Dirst',175149),[
('csv_out.csv\ncat_out_ab_cd.txt\ndss_out.txt','abcd'),('csv_x.csv\nrep_x_banana_a_e.txt\ndsl_x.txt','benene\n'),('dsc_testing_2.txt','s'),('csv_v.csv\nsub_v_water_1_3.txt\ndss_v.txt','ate')],'cat_missing_a_b.txt')
}
labels={k:[n,d+' / CPython WASI'] for k,(n,d,*_) in data.items()}
def register(reg):
 for k,(n,d,ref,t,bad) in data.items():reg(k,'python',['-B','/tools/ivy50637a/guest.py',k],t,ref)
