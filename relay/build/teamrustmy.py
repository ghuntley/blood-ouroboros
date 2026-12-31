import json
def verse(s):
 return json.dumps(s,ensure_ascii=False).replace('{','\\{').replace('}','\\}')+'\n'
wrap={'verse_rs':verse}
labels={'verse_rs':['Verse (verse-rs subset)','WhiteSmoogy/verse']}
def register(reg):
 reg('verse_rs','teamrustmy',[],[('6*7','42'),('"Hi"','Hi'),('"a\\nb"','a\nb')],'github.com/WhiteSmoogy/verse')
