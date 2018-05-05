#setup global serial info {'readable name':port}
#this must be setup if you want to use serial mode in ~/.janit/janit.cfg
serialMap = {'switch1':0,
             'switch2':1,
             'switch3':2,
             'switch4':3,
             'switch5':4,
             'switch6':5,
             'switch7':6,
             'switch8':7,
             'switch9':8,
             'switch10':9}

#make command 
def serial(args):
  if len(args) < 1:
    return
  
  name = " ".join(args).strip()
  if name in serialMap.keys():
    yield 'echo "ctal + a, ctal + q\nToExit"'
    yield 'picocom /dev/ttyUSB' + str(serialMap[name])
    
    
def tab_serial(cmdStr):
  canReturn = []
  for key in serialMap.keys():
    canReturn.append('serial ' + key)
  return canReturn
