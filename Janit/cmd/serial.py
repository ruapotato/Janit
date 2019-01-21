#setup global serial info {'readable name':port}
#setup serial mode in ~/.janit/janit.cfg
def serial(args):
  if len(args) < 1:
    return
  
  name = " ".join(args).strip()
  if name in janit.importedSerial.keys():
    yield 'clear'
    yield 'echo "hi"'
    yield 'picocom /dev/ttyUSB' + str(janit.importedSerial[name][0]) + " -b " + str(janit.importedSerial[name][1])
    yield "..."
    
    janit.time.sleep(.2)
    janit.os.write(janit.masters[janit.outPutScreen], "\n\n".encode())
    
    
def tab_serial(cmdStr):
  canReturn = []
  for key in janit.importedSerial.keys():
    canReturn.append('serial ' + key)
  return canReturn


