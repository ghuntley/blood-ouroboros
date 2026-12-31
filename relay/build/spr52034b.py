def prog(s):
 return ('<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>\n'
 '<program><header><catrobatLanguageVersion>0.999999993</catrobatLanguageVersion>'
 '<programName>Example</programName><scenesEnabled>true</scenesEnabled>'
 '<screenHeight>1080</screenHeight><screenWidth>1920</screenWidth></header>'
 '<settings/><scenes><scene><name>Scene 1</name><objectList><object type="Sprite" name="Background">'
 '<lookList/><soundList/><scriptList><script type="StartScript" posX="0.0" posY="0.0"><brickList>'
 +s+'</brickList><commentedOut>false</commentedOut></script></scriptList>'
 '<nfcTagList/><userVariables/><userLists/><userDefinedBrickList/></object></objectList></scene></scenes>'
 '<programVariableList/><programListOfLists/><programMultiplayerVariableList/></program>\n')
def brick(kind,field,t,val,children=''):
 val=str(val).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
 return '<brick type="'+kind+'"><commentedOut>false</commentedOut><formulaList><formula category="'+field+'"><additionalChildren/><type>'+t+'</type><value>'+val+'</value></formula></formulaList>'+children+'</brick>'
def say(x):return brick('SayBubbleBrick','STRING','STRING',x)
def repeat(n,code):return brick('RepeatBrick','TIMES_TO_REPEAT','NUMBER',n,'<loopBricks>'+code+'</loopBricks>')
def cat(s):return prog(say(s))
wrap={'catrobat34':cat}
labels={'catrobat34':['Catrobat','StartScript, repeated brick lists and speech bubble transcript / CPython WASI']}
controls=[(cat('x < y & z'),'x < y & z'),(prog(repeat(3,say('Hi'))),'HiHiHi'),(prog(repeat(2,say('A')+repeat(2,say('!')))),'A!!A!!'),(prog(repeat(0,say('x'))+say('y')),'y')]
negative=prog('<brick type="InvalidBrick"/>')
ref='github.com/Catrobat/Catroid/tree/da8385e36d66683806850628a413e477d4bbd9cf'
def register(reg):reg('catrobat34','python',['-B','/tools/spr52034b/run.py'],controls,ref)
