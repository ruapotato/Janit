#setup global serial info {'readable name':port}
#setup serial mode in ~/.janit/janit.cfg
def serial(args):
  if len(args) < 1:
    return
  
  name = " ".join(args).strip()
  #janit.debug(name, Level=3)
  if name in janit.importedSerial.keys():
    KEY = str(janit.importedSerial[name][0])
    allKeys = _readKeys()
    TTY = ""
    if KEY in allKeys:
      TTY = allKeys[KEY]
    else:
      janit.debug("\nCannot open serial device with KEY: " + KEY + "\nTry running 'serialKeys' for available devices.\n", Level=3)
      #janit.debug(f"Cannot find Key: {TTY}\nTry running 'serialKeys' for available devices." + Level=3)
      return
    yield 'clear'
    yield 'picocom ' + TTY + " -b " + str(janit.importedSerial[name][1])
    yield "..."
    
    janit.time.sleep(.2)
    janit.os.write(janit.masters[janit.outPutScreen], "\n\n".encode())
    
    
def tab_serial(cmdStr):
  canReturn = []
  for key in janit.importedSerial.keys():
    canReturn.append('serial ' + key)
  return canReturn

def _readKeys():
  returnData = {}
  for ttyUSB in janit.glob.glob("/dev/ttyUSB*"):
    command = f"udevadm info -q path -n {ttyUSB}".split()
    out,error = janit.subprocess.Popen(command, stdout=janit.subprocess.PIPE,stderr=janit.subprocess.STDOUT).communicate()
    KEY = str(out).split("/")[8]
    KEY = KEY.split('-')[-1]
    KEY = KEY.split(':')[0] #bug fix for ubuntu
    returnData[KEY] = ttyUSB
    #janit.print(f"{ttyUSB}: {KEY}")
  return returnData
  

def serialKeys(args):
  yield """
  clear;echo 'TTY: Key';for ttyUSB in `ls /dev/ttyUSB*`
  do
    echo -n "$ttyUSB: "
    udevadm info -q path -n $ttyUSB | cut -d '/' -f9 | cut -d '-' -f2 | cut -d ':' -f1
  done
  """
