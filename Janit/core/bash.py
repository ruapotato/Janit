#this will run and yield the output of bash and will display its output in the top blue box

def getSlaves():
  raw = getSlavesRaw()
  returnData = []
  for lessRaw in raw.strip('/').split('/'):
    returnData.append("/dev/pts/" + str(lessRaw))
  return returnData

def getSlavesRaw():
  os.lseek(slaveFd, 0, os.SEEK_SET)
  buf = mmap.mmap(slaveFd, mmap.PAGESIZE, mmap.MAP_SHARED, mmap.PROT_READ)
  msg = str(buf.readline())
  #debug(msg[:200], Level=2)
  msg = ':'.join(msg.split(':')[:-1]).split("'")[-1]
  return(msg)

def addSlave(PID):
  global slaves
  offset = getSlavesRaw()
  offset = len(offset)
  #debug("Useing offset of: " + str(offset), Level=2)
  os.lseek(slaveFd, offset, os.SEEK_SET)
  buf = mmap.mmap(slaveFd, mmap.PAGESIZE, mmap.MAP_SHARED, mmap.PROT_WRITE)
  TTY = subprocess.check_output(['ps', 'hotty', str(PID)]).strip().decode()
  TTY = TTY.split("pts")[-1] + ":" # cut off pts and add a : for spacing
  #slaves.append(TTY)
  for index in range(offset, offset + len(TTY)):
    buf[index] = ord(TTY[index - offset])
  #buf.write(TTY.encode())
  #debug("Slaves: " + getSlavesRaw(), Level=2)
  

def bashAttach(nativeBash=True,OS='na'):
  global outputData
  global outPutScreen
  global bashProcessList
  global masters
  global slaves
  #run bash while piping it's ouput/err/in to new pts
  
  #init process list if needed
  if 'bashProcessList' not in list(globals().keys()):
    bashProcessList = []
  #attach to current screen
  myScreen = outPutScreen
  

  if nativeBash:
    bashCMD = "bash"
  else: #deprecated
    bashCMD = "bash"

  #Thanks! https://stackoverflow.com/a/52157066/5282272
  # fork this script such that a child process writes to a pty that is
  # controlled or "spied on" by the parent process
  
  (child_pid, newMasterHandle) = pty.fork()
  masters.append(newMasterHandle)
  # A new child process has been spawned and is continuing from here.
  # The original parent process is also continuing from here.
  # They have "forked".

  if child_pid == 0:
    debug("This is the child process fork, pid %s" % os.getpid(), Level=2)
    #debug("Child process will run a subprocess controlled by the parent process", Level=2)
    #debug("All output, including this text, will be written to a pty and handled ", Level=2)
    #debug("by the parent process.", Level=2)
    addSlave(os.getpid())
    #TTY = "/dev/" + subprocess.check_output(['ps', 'hotty', str(os.getpid())]).strip().decode()
    #debug("TTY: " + TTY, Level=2)
    #debug(str(os.ttyname(masters[-1])), Level=2)
    # redirect stdout/stderr if you want to here
    #slaves.append(TTY)
    
    bashProcessList.append(subprocess.run(bashCMD))
      
  
  else:
    debug("This is the parent process fork, pid %s" % os.getpid(), Level=2)
    #debug("the fd being read from, %s, is not stdout nor stderr; it is " % bashProcessList[-1], Level=2)
    #debug("simply what the child is trying to write to its tty. ", Level=2)
    #debug("stdout/stderr are combined along with terminal escape codes.", Level=2)
    debug(getSlaves(), Level=2)
    #print()
    # Read initial output of child process before "typing" anything in its pty
    sys.stdout.write(os.read(masters[-1], 1024).decode())
    #print()

    # Run any bash commands you want. I/O to the fd is handled as if you are typing
    # at a terminal.
    #os.write(fd, "ls\n".encode())
    #os.write(fd, "which git\n".encode())
    # you can even test tab completions
    #os.write(fd, "git sta\t\t".encode())
    
    while True:
      try:
        data = os.read(masters[myScreen], 1026)
      except Exception:
        time.sleep(.2)
        continue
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
    try: #If tty are opened fast, this can crash
      os.write(masters[outPutScreen], cmd.encode())
    except Exception:
      time.sleep(.2) #wait for tty
      bashRun(cmd)
  else:
    os.write(masters[0], cmd.encode())
  #for byte in cmd + "\n":
    #os.write(master, bytes(byte, 'utf-8'))



