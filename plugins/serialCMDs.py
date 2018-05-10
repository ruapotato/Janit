#setup global serial info {'readable name':port}
#setup serial mode in ~/.janit/janit.cfg
"""
importedSerial = {'swj5d':0,
             'swj4d':1,
             'swj6a':2,
             'swj3b':3,
             'swj4c':4,
             'swj5c':5,
             'swj2b':6,
             'swj4a':7,
             'swjIT':8,
             'swj6b':9,
             'swj2c':10,
             'swj3a':11,
             'swj5b':12,
             'swj2d':13,
             'swj4b':14,
             'swj2a':15}
"""
#make command 
def serial(args):
  global importedSerial
  if len(args) < 1:
    return
  
  name = " ".join(args).strip()
  if name in importedSerial.keys():
    yield 'echo "ctal + a, ctal + q\nToExit"'
    yield 'picocom /dev/ttyUSB' + str(importedSerial[name][0]) + " -b " + str(importedSerial[name][1])
    
    
def tab_serial(cmdStr):
  global importedSerial
  canReturn = []
  for key in importedSerial.keys():
    canReturn.append('serial ' + key)
  return canReturn
