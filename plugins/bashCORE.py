#this will run and yield the output of bash and will display its output in the top blue box
def bashAttach():
  global outputData
  global outPutScreen
  global bashProcessList
  #run bash while piping it's ouput/err/in to new pts
  
  #init process list if needed
  if 'bashProcessList' not in list(globals().keys()):
    bashProcessList = []
  #attach to current screen
  myScreen = outPutScreen
  bashCMD = "bash"
  #tailCMD="echo 1; sleep 1; echo 2"
  
  bashProcessList.append( subprocess.Popen(bashCMD, preexec_fn=os.setsid, stdin=slaves[myScreen], stdout=slaves[myScreen], stderr=slaves[myScreen], universal_newlines=True, shell=True) )
  while bashProcessList[myScreen].poll() is None:
    data = os.read(masters[myScreen], 1026)
    #debug(str(myScreen) + " new data " + str(data))
    yield data



#will Attach to current screen
def bashScreenRef():
  global streams
  global screens
  global outputData
  global outPutScreen
  global InputFocus
  global TTYReady
  
  #store current output screen
  debug("OPENING SCREEN WITH DISPLAY: " + str(outPutScreen))
  thisOutputScreen = outPutScreen
  outputIndex = 0
  for outputBit in bashAttach():
    
    if not RUNNING:
      debug("end bash")
      exit()
    #debug("outputBit: " + str(outputBit))
    
    #feed vt100 into pyte
    streams[thisOutputScreen].feed(outputBit)
    #read screen data
    tmpData = screens[thisOutputScreen].buffer
    #for l in range(0, 24):
      #for r in range(0,80):
        #debug(str(l) + " " + str(r) + str(screens[thisOutputScreen].buffer[l][r]), Level=2)


    

    if tmpData != "":
      outputData[thisOutputScreen] = tmpData
      
      """
      #I might reuse this code for history buffer. 
      for line in tmpData:
        #add data to outputData for this screen
        outputData[thisOutputScreen].append(line)
        outputIndex = outputIndex + 1
        
      #trim data (so we don't end up with really big lists. 2X bashBuffSize is max size)
      if outputIndex/2 > bashBuffSize:
        debug("buff clear")
        outputData[thisOutputScreen] = outputData[thisOutputScreen][-bashBuffSize:]
        #don't let it go too far over the limit
        #outputData[thisOutputScreen].pop()
      """
      #outputData[thisOutputScreen] = outputData[thisOutputScreen][-bashBuffSize:]
      #only push update if this is the active screen.
      if outPutScreen == thisOutputScreen and TTYReady:
        debug("printing data to stdout")
        updateDisplay(std="out")
      

def bashRun(cmd, ctlTerm=False):
  cmd = cmd + "\n"
  if not ctlTerm:
    os.write(masters[outPutScreen], cmd.encode())
  else:
    os.write(masters[0], cmd.encode())
  #for byte in cmd + "\n":
    #os.write(master, bytes(byte, 'utf-8'))



