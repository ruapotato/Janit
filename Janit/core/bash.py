#this will run and yield the output of bash and will display its output in the top blue box


def bashAttach(nativeBash=True,OS='na'):
  global outputData
  global outPutScreen
  global bashProcessList
  #run bash while piping it's ouput/err/in to new pts
  
  #init process list if needed
  if 'bashProcessList' not in list(globals().keys()):
    bashProcessList = []
  #attach to current screen
  myScreen = outPutScreen
  

  if nativeBash:
    bashCMD = "bash"
  else: #deprecated
    """
    socketConnected = False
    #this will keep the tty open and alow for us to connect with: setsid sh -c 'bash <> /dev/pts/8 >&0 2>&1'
    bashCMD = "sleep infinity"
    #debug("INFO NEEDED: " + os.ttyname(slaves[myScreen]), Level=2)
    socketFile = "/tmp/" + OS + "_janit"
    debug("Try", Level=2)
    try:
      s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
      s.connect(socketFile)
      socketConnected = True
    except Exception:
      debug("Cannot open socket(Host OS fallback): " + socketFile, Level=3) 
      socketConnected = False
    #check if we
    if socketConnected:
      #get user
      #debug("FishFOdd " , Level=2)
      user = os.getlogin() #get owner of controlling terminal.
      passwdFile = open("/home/"+user+"/.janit/.shit").readlines()[0].strip()
      ttyName = os.ttyname(slaves[myScreen]).split("/")[-1]
      #debug("INFO NEEDED2: " + ttyName, Level=2)
      msg = user + ':' + ttyName +':' + passwdFile
      msg = str.encode(msg)
      s.send(msg)
      #data = s.recv(1024)
      s.close()
    else:
    """
    bashCMD = "bash"
      
  #this will run local bash
  #bashCMD = "bash"
  #tailCMD="echo 1; sleep 1; echo 2"
  
  
  debug("running shell CMD: " + bashCMD + " " + OS, Level=1)
  #start bash shell
  bashProcessList.append( subprocess.Popen(bashCMD, preexec_fn=os.setsid, stdin=slaves[myScreen], stdout=slaves[myScreen], stderr=slaves[myScreen], universal_newlines=True, shell=True) )
  debug("ran shell CMD: " + bashCMD + " with OS:" + str(masters), Level=1)
  #check if we have a new OS shell that connected (chroot/systemd)
  if bashCMD != "bash":
    pass #DEPRECATED
    """
    #change prompt color and name
    if OS == "arch":
      cmd = 'export PS1="\\e[34mArch:\\u@\\h \\w> \\e[m "\n'
    elif OS == "ubuntu":
      cmd = 'export PS1="\\e[35mUbuntu:\\u@\\h \\w> \\e[m "\n'
    elif OS != "":
      cmd = 'export PS1="\\e[32m' + OS + ':\\u@\\h \\w> \\e[m "\n'
    else:
      cmd = ""
    os.write(masters[myScreen], cmd.encode())
  #else:
    #cmd = 'export PS1="\\e[32mopenSuSE:\\u@\\h \\w> \\e[m "'
  """
    
    
  while bashProcessList[myScreen].poll() is None:
    #debug("shell CMD out..", Level=2)
    data = os.read(masters[myScreen], 1026)
    
    #debug(str(myScreen) + " new data " + str(data))
    yield data



#will Attach to current screen
def bashScreenRef(**kwargs):
  global streams
  global screens
  global outputData
  global outPutScreen
  global InputFocus
  global TTYReady
  global historyBuffer
  global bashBuffSize

  #store current output screen
  debug("OPENING SCREEN WITH DISPLAY: " + str(outPutScreen))
  thisOutputScreen = outPutScreen
  outputIndex = 0
  for outputBit in bashAttach(**kwargs):
    
    if not RUNNING:
      debug("end bash")
      exit()
    #debug("outputBit: " + str(outputBit))
    
    #feed vt100 into pyte
    streams[thisOutputScreen].feed(outputBit)
    #read screen data
    tmpData = screens[thisOutputScreen].buffer
    #debug(str(screens[thisOutputScreen].HistoryScreen(5,5,history=100,ration=0.5)), Level=2)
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



