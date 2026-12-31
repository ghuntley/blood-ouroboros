def minpush(s):
 return "{start:'"+s.replace('"','"[22]\'')+'"d0DL_:stop}\n'
def rprogn(s):
 assert not s.startswith('~')
 return '"'+s.replace('"','"\'"\'"')+'"\n'
wrap={'minpush':minpush,'rprogn':rprogn}
labels={'minpush':['Minpush','Deepfriedice/Minpush'],'rprogn':['Reverse Programmer Notation','TehFlaminTaco/Reverse-Programmer-Notation']}
def register(reg):
 for n,a,b in [
 ('minpush',('{start:d65D.:stop}','A'),('{start:[4261]d0DL_:stop}','Ba')),
 ('rprogn',('6 7 *','42'),('2 3 +','5'))]:
  reg(n,'lua',['/tools/teamluas/'+n+'.lua'],[a,b,(wrap[n]('a"b\'c\n'),'a"b\'c\n')],'github.com/'+labels[n][1])
