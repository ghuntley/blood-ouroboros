def wl(s):
    quote="'"
    data=s.replace('\\','\\\\').replace(quote,'\\'+quote).replace('\n','\\n')
    data=data.replace('"',r"\(WeLiveWeLoveWeLoveWeLoveWeLiveWeLoveWeLie)")
    return 'OnceUponATime\n'+quote+data+quote+'\nWereTheWordsOf Data\nToFind Data\n'
labels={'wlwlwl':['WLWLWL','Independent WLWLWL interpreter / CPython WASI']}
wrap={'wlwlwl':wl}
def register(reg):
    def test(s,out):return 'OnceUponATime\n'+s,out
    reg('wlwlwl','python',['-B','/tools/pulse03c/wl.py'],[
      test('VoiceInside WeLiveWeLoveAndWeLiveWeLie','2.5'),
      test('Hello Count\nTheresA WeLiveWeLiveWeLie Inside Count\nWalkAlong Count\nVoiceInside Count\nTheresA BlueAs(Count, WeLiveWeLie) Inside Count\nEverythingWillBeAllRight','321'),
      test('"ab"\nWereTheWordsOf Data\nTheresA RareAs(Data like WeLoveWeLie, WeLiveWeLie) Inside Data like WeLoveWeLie\nToFind Data','bb'),
      test('IsThatAPlace HeLied(ThePathUnknown,ThePathUnknown)\nVoiceInside Mushrooms(WeLiveWeLiveWeLoveWeLie, WeLiveWeLiveWeLiveWeLie)\nEverythingWillBeAllRight','42'),
      (wl('a"b\'c\\d\n'),'a"b\'c\\d\n')],'esolangs.org/w/index.php?title=WLWLWL&oldid=124997')
