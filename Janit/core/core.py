#!/usr/bin/python3

#debug settings
debugging = False
CriticalDebug = True

#shit fix for black terms
#BLACKTERM = True
#white terms
BLACKTERM = False

#check if we are running over ssh
if 'SSH_CONNECTION' in os.environ.keys():
  #remove ssh flag (so we can add an auto start to .bashrc without looping in ssh)
  del os.environ['SSH_CONNECTION']





###################Setup Global Vars#######################
#############Stuff####################
global outputStart
global outPutScreen #used to ctrl which screen is active
global outputData #   only used to init new bash session
global renderedData #init as well...
global masters #bash sessions input
global autocomplete
global menuShowing
global menuFilter
global objectOfAttention
global menuAutoComp
global MENU_CAN_RUN
global screens
global streams
global InputFocus
global RUNNING
global importedCMD
global lowerImportedCMD
global TTYReady
global forceWhileLoop
global c
global rawC
global inputIndex
global canComplete
global promptIndex
global commandText
global maxInputSize
global inputline
global inputOffset
global doResize
global termSize
global oldTermSize
global openWindows
global bashThreads
global renderWhere
global historyBuffer
global bashBuffSize
global lastSplit
global lastResize

RUNNING = True

bashBuffSize = 400
historyBuffer = [[]]
CLICK_MAP = []
#Types atm:
#menu: loads .desktop apps
#serial: parse commands for serial switch interface
role = ["menu", "serial"]
WM = True
initCMD = ""
keyLayout = 'Linux'
importedSerial = {}
importedSSH = {}

#importedCMD = []
inputIndex = (0,0)

#track last resize
lastResize = time.time()
DORESIZE = False
#used to hold name of open windows
openWindows = []

#prompt settings
promptTxt = "# "

#vars used to hold pyte objs
streams = []
screens = []
drawing = False

#var used for data display
outputData = [[]]
renderedData = [[]]
canComplete = []


outPutScreen = 0
inputData = []

menuAutoComp = []

#prompt/color settings
#
# 0:white or black(default term color), 1:red, 2:green, 3:yellow, 4:blue, 5:magenta, 6:cyan, and 7:white
# black is white... I don't care why.


colors = {'red':1, 'green':2, 'yellow':3, 'blue':4, 'magenta':5, 'cyan':6, 'white':7, 'default':0}

colorMap = []
defaultColorMap = []


#bash settings
runDir = "/tmp/"
#(child_pid, newMasterHandle) = pty.fork()
#masters = [newMasterHandle]
masters = []
slaves = []
slaveFd, tmpfile = tempfile.mkstemp()
os.write(slaveFd, b'\x00' * mmap.PAGESIZE)
os.lseek(slaveFd, 0, os.SEEK_SET)
#master, slave = pty.openpty()
#masters = [master]
#masters = [slave]
TTYReady = False

#modules for command 0_o
initModules = []

desktopApplications = {}
applicationCategories = {}
applicationByType = {}

menuShowing = False
#default menu: syntax {'MENUENTRY': ['categorie1', 'categorie2']}
mainMenuCategories = [{'Utility': ['Accessibility', 'System']}, 
                      {'Development': ['Development']}, 
                      {'Games': ['Games', 'Game']}, 
                      {'Graphics': ['Graphics']}, 
                      {'Internet': ['Network']}, 
                      {'Multimedia': ['AudioVideo']}, 
                      {'Office': ['Office']}, 
                      {'System': ['System', 'Settings']}, 
                      {'Other': ['Core', 'Settings', 'Screensaver']}]

#(just a list of the keys from mainMenuCategories) more readable... :/
mainMenuCategoriesNameArr = []



for categorie in mainMenuCategories:
  mainMenuCategoriesNameArr.append(list(categorie.keys())[0])

#init filter
menuFilter = ["Applications", ""]

#setup a list of categories based on the above
mainMenuCatList  = []
for tmp in mainMenuCategories:
  keyName = list(tmp.keys())[0]
  mainMenuCatList.append(keyName)

#create var that will hold tab options


#this will hold all autocomplete data (loaded in initCon)
autocompleteInfo = []

#this will hold autocomplete atm suggestions
autocomplete = []


#keep track of screen threading
screenThread = ""
callBackDisplay = False
displayCallbackArgs = {}

#what we are running command for
objectOfAttention = []


promptIndex = 0

#other global things...
scriptPath = os.path.dirname(os.path.realpath(__file__))



#used for displayupdate
skipLines = []

lastSplit = "1" #keep track of the last screen split


#set to true when screen need resized
doResize = False
#used to find resize
oldTermSize = ()




#setup COLOR
#stdscr = curses.initscr()
#curses.noecho()
#stdscr.keypad(1)







#####################Define function used by console##############################



#Level 1 is info (Sent to a log file only if debug in True)
#Level 2 will go into a log file
#Level 3 will print in janit and is user visible
def debug(error, newLine='\n', Level=1):
  global debugging
  global CriticalDebug
  global outPutScreen
  critBug = Level > 1
  critBug = critBug and CriticalDebug

  
  if Level >= 3:
    try:
      slaves = getSlaves()
      plusColor = '\033[0;31m' + str(error) + '\n\033[0m'
      tty = open(slaves[outPutScreen], "wb+", buffering=0)
      tty.write(plusColor.encode())
    except Exception:
      critBug = True
    #os.write(masters[outPutScreen], plusColor.encode())
  
  if debugging or critBug:
    debugLog = open('/tmp/janitDebug.txt', 'a+')
    debugLog.write(str(error) + newLine)
    debugLog.close()

#screen is the tty number to show the msg on. current is the active tty

def print(msg, std='out', append=False, screen='current'):
  try:
    slaves = getSlaves()
  except Exception as E:
    debug("Could not pull tty for print", Level=2)
  try:
    plusColor = '\033[0;32m' + str(msg) + '\n\033[0m'
    
    #debug(f"Master: {len(masters)}\nSlaves: {len(slaves)}", Level=2)
    

    if screen=='current':
      tty = open(slaves[outPutScreen], "wb+", buffering=0)
      #os.write(masters[outPutScreen], plusColor.encode())
    elif isinstance(screen, int) and screen <= len(masters):
      tty = open(slaves[screen], "wb+", buffering=0)
      #os.write(masters[screen], plusColor.encode())
    else:
      tty = open(slaves[outPutScreen], "wb+", buffering=0)
      #os.write(masters[outPutScreen], plusColor.encode())
    tty.write(plusColor.encode())
  except Exception as E:
    debug("Error printing: " + str(E), Level=2)
    #raise(E)


#ctrl + z does not show up as a key in janit. We have to handle this out of the main loop.
def ctrlZhandler(signum, frame):
  global rawC
  global c
  global forceWhileLoop
  global InputFocus
  
  if InputFocus == "bash":
    rawC = b'\032'
    os.write(masters[outPutScreen], rawC)


signal.signal(signal.SIGTSTP, ctrlZhandler)


def resizeTrigger(signum, frame):
  global DORESIZE
  DORESIZE = True
  vtClear()
  

signal.signal(signal.SIGWINCH, resizeTrigger)

#resize all ttys #TODO move all resize code out of janit.py
def resizeHandler():
  global forceWhileLoop
  global c
  global TTYReady
  global termSize
  global screens
  global commandText
  global doResize
  global masters
  global maxInputSize
  global inputline
  global outputStart
  global outPutScreen
  global lastSplit
  global renderWhere
  global lastResize
  global RUNNING
  global DORESIZE
  
  while RUNNING:
    time.sleep(.7)
    if DORESIZE:
      DORESIZE = False
      #forceWhileLoop = True
      #c = "KEY_RESIZE"
      
      #check we don't spam this call
      if time.time() - lastResize < 0.1:
        debug("Resized too fast", Level=2)
        debug(time.time() - lastResize, Level=2)
        lastResize = time.time()
        return
      else:
        debug(time.time() - lastResize, Level=2)
        lastResize = time.time()
        
      try:
        TTYReady = False
        
        termSize = vtSize()
        debug("Resizing to: " + str(termSize), Level=1)

        if str(outPutScreen) in lastSplit:
          #resplit screen after resize
          split(lastSplit)
          #janit.debug("Split: " + janit.lastSplit, Level=2)
        else:
          split(str(outPutScreen))
          #janit.debug("Split: " + str(janit.outPutScreen), Level=2)
          #renderWhere[0][
        #janit.debug("Data0: " + str(janit.renderWhere), Level=2)



        maxInputSize = termSize[1] - 5
        inputline = termSize[0] - 1
        outputStart = termSize[0] - 4
        #loop all screen and resize:
        for screenData in renderWhere:
          if len(screens) - 1 < screenData[0]:
            #TTY is not setup
            debug("SKIPPING ", Level=2)
            continue
          #janit.debug("Data: " + str(screenData), Level=2)
          screens[screenData[0]].resize(screenData[3], screenData[4])
          screens[screenData[0]].set_margins(screenData[3], screenData[4])
          winSize = struct.pack("HHHH", screenData[3], screenData[4], 0, 0)
          fcntl.ioctl(masters[screenData[0]], termios.TIOCSWINSZ, winSize)
          commandText = ""
        #janit.InputFocus = "janit"
        #vtClear()
        debug("Done resizing ", Level=2)
        updateDisplay(rerender = True)
      except Exception:
        debug("Cannot resize", Level=2)
  #forceWhileLoop = True
  #c = ""
  #doResize = False
  
  ##print("Resizing:")
#signal.signal(signal.SIGWINCH, resizeHandler)
#setup resize Handler 
resizer = threading.Thread(target=resizeHandler, args=[])
resizer.start()

def mkconfig():
  configFolder = os.path.expanduser("~/.janit/")

  #make folder ~/.janit
  if not os.path.isdir(configFolder):
    os.makedirs(configFolder)

  #write default config:
  config = "initCMD=tty\nrole=menu\nwm=True\n"
  with open(configFolder+"janit.cfg", "w+") as newConfigFile:
    newConfigFile.write(config)

  #write passwd file for user switching
  with open(configFolder+".shit", "w+") as newpasswd:
    #write 30 random lowercase/digits to newpasswd
    newpasswd.write(''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(30)))
    #chmod 600
    os.chmod(configFolder+".shit", 0o600)



def loadUserConfig(Failed=False):

  #Shit we will load into
  global role
  global initCMD
  global keyLayout
  global importedSerial
  global importedSSH
  global WM


  #get full path
  configPath = os.path.expanduser("~/.janit/janit.cfg")
  #check if we have a config file for this user
  if os.path.exists(configPath):
    configLines = open(configPath).readlines()
    #load config
    for configLine in configLines:
      #load initCMD from config
      if configLine.startswith("initCMD"):
        initCMD = configLine.split("=")[-1].strip()

      #load role from config
      elif configLine.startswith("role"):
        role = configLine.split("=")[-1].strip()

      #load if we are doing the Window managmnet
      elif configLine.startswith("wm"):
        if "False" == configLine.split("=")[-1].strip():
          WM=False
        else:
          WM=True
        debug("WINMAN: " + str(WM), Level=2)
      #load Key layout
      elif configLine.startswith("windows_controls=True"):
        keyLayout = "Windows"

      #load serial connections
      #serial:Switch name:1.1.1:115200
      if configLine.startswith("serial"):
        splitSerialConfig = configLine.split(":")
        readableName = splitSerialConfig[1]
        port = splitSerialConfig[2]
        speed = splitSerialConfig[3]
        importedSerial[readableName] = [port, speed]

      #load SSH connections
      #ssh:<readable name>:user:IP:Port
      #ssh:testing:root:192.168.1.1:55
      if configLine.startswith("ssh"):
        splitSSHConfig = configLine.strip().split(":")
        readableName = splitSSHConfig[1]
        user = splitSSHConfig[2]
        IP = splitSSHConfig[3]
        #check if we have a port setup
        if len(splitSSHConfig) == 5:
          port = splitSSHConfig[4]
        else:
          port = "22"
        
        importedSSH[readableName] = [user,IP,port]
      
      debug(configLine)
  else:

    #No config file... Let's make one
    mkconfig()
    #only try to make a config file one time.
    if Failed:
      #print("Crit Error loading config")
      debug("Crit Error loading config")
      RUNNING = False
    
    loadUserConfig(Failed=True)


def initCon():
  global initModules
  
  global colorMap
  global defaultColorMap
  global promptColor
  global completeColor
  global outputColor
  global errorColor
  global menuColor
  global highlightColor
  global topColor
  global scriptPath
  global renderWhere

      #getAutoComplete
      #autocompleteString = "autocompleteInfo.append(" + mod + ".autoComp)"

      #debug(autocompleteString)

      #exec(autocompleteString)
  
  os.system("stty -icanon -echo")
  #os.system("stty -icanon -drain")
  #os.system("ocrnl")
  """
  curses.start_color()
  curses.use_default_colors()
  
  colorIndex = 0

  #setup defaultColorMap
  #setup default default
  try:
    curses.init_pair(colorIndex, -1, -1)
    defaultColorMap.append(colorIndex)
  except Exception:
    debug("Error adding color: " + str([colorIndex, -1, -1]), Level=2)
    #curses.init_pair(colorIndex, 1, 0)
    #defaultColorMap.append(colorIndex)
  yourmom = range(0, 8)
  #but why bob...
  for bob in yourmom:
    try:
      curses.init_pair(colorIndex, bob, -1)
      defaultColorMap.append(colorIndex)
    except Exception:
      debug("Error adding color: " + str([colorIndex, bob, -1]), Level=2)
    
    
    colorIndex = colorIndex + 1



  #black text
  for i in range(0, 8):
    colorMap.append([])
    for i_again in range(0, 8):
      colorMap[-1].append([])
      try:
        if i == 7:
          curses.init_pair(colorIndex, i_again, -1)
          #debug("added color: " + str([colorIndex, i_again, i]), Level=2)
        else:
          curses.init_pair(colorIndex, i_again, i)
          #debug("added color: " + str([colorIndex, i_again, i]), Level=2)
      except Exception:
        debug("Error adding color: " + str([colorIndex, i_again, i]), Level=2)
          #curses.init_pair(colorIndex, 0, 0)
      #keep track of what the colorIndex is for this color
      colorMap[-1][-1] = colorIndex
      colorIndex = colorIndex + 1
  
  
  
  """
  """
  promptColor = colorMap[colors['default']][colors['white']]
  completeColor = colorMap[colors['magenta']][colors['white']]
  highlightColor = colorMap[colors['magenta']][colors['white']]
  outputColor = colorMap[colors['default']][colors['white']]
  errorColor = colorMap[colors['white']][colors['red']]
  menuColor = colorMap[colors['blue']][colors['red']]
  topColor = colorMap[colors['default']][colors['white']]
  """
  #setup 
  termSize = vtSize()
  #[[screen1, startLine, startcol, numLines, numCol],
  #[screen2, startLine, startcol, numLines, numCol]]
  
  #renderWhere = [[1,0,0,int((termSize[0]-2)/2),termSize[1]],
                 #[0,int((termSize[0]-2)/2),0,int((termSize[0]-2)/2),termSize[1]]]
  renderWhere = [[1,0,0,int(termSize[0]-2),termSize[1]]]
  debug(renderWhere, Level=2)
  
  """
  promptColor = colorMap[colors['default']][colors['white']]
  completeColor = colorMap[colors['magenta']][colors['white']]
  outputColor = colorMap[colors['default']][colors['white']]
  errorColor = colorMap[colors['white']][colors['red']]
  menuColor = colorMap[colors['blue']][colors['white']]
  topColor = colorMap[colors['default']][colors['white']]
  """
    #if color is light we want black text
    #if i in [7,6,3]:
      #curses.init_pair(i, curses.COLOR_BLACK, i);
    #else:
      #curses.init_pair(i, curses.COLOR_WHITE, i);
    #curses.init_pair(i, i, -1); #with default backgound


#return
def findAlike(filePath, direction='next'):
  """
  recursively walk directory to specified depth
  :param path: (str) the base path to start walking from
  :param depth: (None or int) max. recursive depth, None = no limit
  :yields: (str) filename, including path
  """

  #find type:
  if "." in filePath:
    fileType = filePath.split(".")[-1]
  else:
    fileType = "unknown"
  debug(fileType)
  
  depth = 2
  path = os.path.dirname(filePath)
  top_pathlen = len(path) + len(os.path.sep)
  foundFiles = []
  for dirpath, dirnames, filenames in os.walk(path):
    dirlevel = dirpath[top_pathlen:].count(os.path.sep)
    if depth and dirlevel >= depth:
      dirnames[:] = []
    else:
      for filename in filenames:
        fullPath = os.path.join(dirpath, filename)
        #only match file with the same .whatever
        if fullPath.endswith(fileType):
          foundFiles.append(fullPath)
  #sort files
  foundFiles = sorted(foundFiles, key=str.lower)
  #find current index
  currentIndex = foundFiles.index(filePath)
  if direction == "next":
    #check if we have a next option...
    if len(foundFiles) > currentIndex + 1:
      return foundFiles[currentIndex + 1]
    else:
      #no next option... just return the input
      return filePath
  if direction == "back":
    #check if we have a next option...
    if 0 <= currentIndex - 1:
      return foundFiles[currentIndex - 1]
    else:
      #no next option... just return the input
      return filePath

  #failed
  return filePath

#def print(text, std='out', append=False, screen='current'):
#  pass
"""
  global outputData
  global outPutScreen
  global outputStart
  global inputData

  if screen == 'current':
    screen = outPutScreen


  if not append:
    if std == 'out':
      outputData[screen].append(text)
    elif std == 'in':
      inputData.append(text)
  else:
    if std == 'out':
      outputData[screen][-1] = outputData[screen][-1] + text
    elif std == 'in':
      inputData[-1] = inputData[-1] + text
  debug("Run full screen update")
  updateDisplay(std=std)
"""


#returns a list of autocomplete that work

#returns files/folders of a path... returns false if path cannot be found
def findFiles(path):
  options = []
  dirName = os.path.dirname(path)
  endPart = path.split(dirName)[-1].strip("/")
  if endPart != "":
    if os.path.isdir(path):
      dirName = path + "/"
  
  if not dirName.endswith("/"):
    dirName += "/"

  #if root dirname is not really a folder
  if not os.path.isdir(dirName):
    return ['wtf']


  #get list of what is in the root of the path
  for name in os.listdir(dirName):
    path = os.path.join(dirName, name)
    if os.path.isdir(path):
      name = name + "/"
    options.append(dirName + name)
  
  return options

#read all runread ouput
def readOut():
  pass #TODO


def understand(someCMD):
  global objectOfAttention
  global menuFilter

  #no target yet.. lets check for some now and return
  if objectOfAttention == []:
    #find if this is a file
    if someCMD.startswith("/") or someCMD.startswith("./") or someCMD.startswith("~"):
      #looks like we have a path or file... lets check
      if os.path.isfile(someCMD):
        tmpType = getMimeType(someCMD)
        objectOfAttention.append(['FILE', someCMD])
        objectOfAttention.append([tmpType, someCMD])
        menuFilter[0] = 'Type'
        menuFilter[1] = tmpType
        #it's a file but what kind? TODO
      if os.path.isdir(someCMD):
        objectOfAttention.append(['DIR', someCMD])
    #IPV4
    if re.match("^(\d{0,3})\.(\d{0,3})\.(\d{0,3})\.(\d{0,3})$", someCMD):
      objectOfAttention.append(['IP', someCMD])
    #we set a new target or we did not.. we don't want to continue.
    debug(objectOfAttention)
    updateDisplay(interfaceOnly=True,  rerender = True)
    return


def openTTY():
  #TODO we don't need this many global vars in here
  global outPutScreen #used to ctrl which screen is active
  global outputData #   only used to init new bash session
  global historyBuffer# needs to be the size of the open screens
  global renderedData #init as well...
  global masters #bash std out err
  global masters #bash sessions input
  global screens
  global streams
  global forceWhileLoop
  global c
  global rawC
  global termSize
  global bashThreads
  
  
  outPutScreen = len(outputData)
  #init new bash session
  if len(outputData) <= outPutScreen:
    termSize = vtSize()
    debug("NEW bash session")
    outputData.append([])
    renderedData.append([])
    historyBuffer.append([])
    
    #kick off shell thread (the middle bash part)
    #masterNew, slaveNew = pty.openpty()
    #masters.append(masterNew)
    #masters.append(slaveNew)
    #open new virt term
    #newScreen = pyte.Screen(termSize[1], termSize[0] - 2)
    debug("Opening tty with size: " + str(termSize), Level=1)
    newScreen = pyte.screens.HistoryScreen(termSize[1],termSize[0] - 2,history=1000,ratio=0.5)
    #debug("80 : " + str(termSize[1]))
    screens.append(newScreen)
    streams.append(pyte.ByteStream(screens[-1]))
    
    streams[-1].escape["N"] = "next_page"
    streams[-1].escape["P"] = "prev_page"
    
    
    #resize tty:
    screens[-1].resize(termSize[0] - 2, termSize[1])
    screens[-1].set_margins(termSize[0] - 2, termSize[1])
    winSize = struct.pack("HHHH", termSize[0] - 2, termSize[1], 0, 0)
    fcntl.ioctl(masters[-1], termios.TIOCSWINSZ, winSize)
  
    #debug(dir(streams.copy), Level=3)
    #wait for tty to be ready
    time.sleep(.02)
    #try to a connect over socket
    bashThreads.append(threading.Thread(target=bashScreenRef))
    bashThreads[-1].start()
    
    bashRun(initCMD)
    c = 'KEY_RESIZE' #force resize
    forceWhileLoop = True






#################Done Defining################
#################Start console################

#bad old way of importing 
"""
#setup initModules
for fileWithCMDs in os.listdir(scriptPath + "/plugins/"):

  #filter stuff
  if "__pycache__" in fileWithCMDs:
    continue
  #lol... builds somthing like:  ['rename', 'tell'] by reading ./plugins/*
  initModules.append(fileWithCMDs.split('.py')[0])
  #debug(fileWithCMDs)
  #debug("audo comp:", Level=2)
  #debug(initModules, Level=2)


sys.path.insert(0, scriptPath + '/plugins/')
for mod in initModules:
  #don't import ewmhCORE if we don't need it
  #if not WM and mod == "ewmhCORE":
  
  if not WM and mod == "ewmhCORE":
    debug("skipping: : " + mod, Level=2)
    continue
  modFile = scriptPath + '/plugins/' + mod + ".py"
  #debug(modFile, Level=2)
  script = ""
  for pythonLine in open(modFile).readlines():
    script = script + pythonLine
    #don't add CORE file defs to auto complete
    if pythonLine.strip().startswith('def') and "CORE" not in modFile:
      defName = pythonLine.split('def')[-1].split('(')[0].strip()
      if defName.startswith("_"):
        continue
      importedCMD.append(defName)
      debug('imported: ' + str(importedCMD))
  #debug("running: " + script, Level=2)
  try:
    exec(script)
  except Exception as e:
    debug('Error Loading ' + modFile, Level=3)
    debug(repr(e), Level=3)

lowerImportedCMD = [x.lower() for x in importedCMD]
"""


