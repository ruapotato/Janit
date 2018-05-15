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
    #If only this worked...
    #yield 'echo "ctal + a, ctal + q\nToExit"'
    #yield 'picocom /dev/ttyUSB' + str(importedSerial[name][0]) + " -b " + str(importedSerial[name][1])
    
    #setup serial #miniterm.py is needed
    yield 'miniterm.py /dev/ttyUSB' + str(importedSerial[name][0])
    time.sleep(.2)
    #send input
    os.write(masters[outPutScreen], "\n\n".encode())
    time.sleep(.3)
    #quit out of miniterm
    for i in '\x1d':
      os.write(masters[outPutScreen], i.encode())
    #wait for serial init
    time.sleep(1.5)

    
    yield 'clear'
    yield 'echo "hi"'
    yield 'picocom /dev/ttyUSB' + str(importedSerial[name][0]) + " -b " + str(importedSerial[name][1])
    
    time.sleep(.2)
    os.write(masters[outPutScreen], "\n\n".encode())
    
    
def tab_serial(cmdStr):
  global importedSerial
  canReturn = []
  for key in importedSerial.keys():
    canReturn.append('serial ' + key)
  return canReturn
