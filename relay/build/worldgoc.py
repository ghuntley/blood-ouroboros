from goteaml import line
def foam(s):
 return "<'|"+line(s).replace(chr(92),chr(92)*2).replace('|',chr(92)+'|')+"|\n"
wrap={'foam':foam}
labels={'foam':['Foam','Original Go subset of Reconcyl/Foam']}
def register(reg):
 reg('foam','worldgocfoam',[],[('# 6 # 7 * .#','42'),('10 [2 * 1 +] ~ <#','21\n'),('1 : + 10 // - .#','8'),(foam('a|b\\c\n'),'a|b\\c\n')],'github.com/Reconcyl/eso/tree/40c63edc34a7f3f2b5fe624e2078f90a1d82ba95/foam')
