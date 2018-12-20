#!/usr/bin/python3
import curses,time,os,sys,threading, subprocess,tty, pty, re, random, pyte, termios, struct, fcntl, importlib, socket, glob, string, signal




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
RUNNING = True

bashBuffSize = 400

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

importedCMD = []
inputIndex = (0,0)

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
master, slave = pty.openpty()
masters = [master]
slaves = [slave]
TTYReady = False

#modules for command 0_o
initModules = []

desktopApplications = {}
applicationCategories = {}
applicationByType = {}

menuShowing = False
#default menu: syntax {'MENUENTRY': ['categorie1', 'categorie2']}
mainMenuCategories = [{'Utility': ['Accessibility', 'System']}, {'Development': ['Development']}, {'Games': ['Games', 'Game']}, {'Graphics': ['Graphics']}, {'Internet': ['Network']}, {'Multimedia': ['AudioVideo']}, {'Office': ['Office']}, {'System': ['System', 'Settings']}, {'Other': ['Core', 'Settings', 'Screensaver']}]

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




#set to true when screen need resized
doResize = False
#used to find resize
oldTermSize = ()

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
    plusColor = '\033[0;31m' + error + '\n\033[0m'
    os.write(slaves[outPutScreen], plusColor.encode())

  if debugging or critBug:
    debugLog = open('/tmp/janitDebug.txt', 'a+')
    debugLog.write(str(error) + newLine)
    debugLog.close()

#screen is the tty number to show the msg on. current is the active tty
def print(msg, std='out', append=False, screen='current'):
  plusColor = '\033[0;32m' + msg + '\n\033[0m'
  
  if screen=='current':
    os.write(slaves[outPutScreen], plusColor.encode())
  elif isinstance(screen, int) and screen <= len(slaves):
    os.write(slaves[screen], plusColor.encode())
  else:
    os.write(slaves[outPutScreen], plusColor.encode())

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



#run command in a thread
def runInThread(function, args):
  global InputFocus
  global forceWhileLoop
  try:
    for bashOut in globals()[function](args):
      #check if this is a cmd for us...
      if bashOut == "...":
        InputFocus = "bash"
        forceWhileLoop =True
        continue
      #pipe bash commands to active bash session
      bashOut = bashOut + '\n'
      os.write(masters[outPutScreen], bashOut.encode())
      #debug("Piping: " + str(bashOut))
  except TypeError:
    debug("done in thread ", Level=2)
    return #no bash commands yielded
  except Exception as e:
    debug("Error running: " + function + "(" + str(args) + ") " + str(repr(e)), Level=2)
    return
  debug("done in thread ", Level=2)
  return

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
      #serial:Switch 1:1:115200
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

      #getAutoComplete
      #autocompleteString = "autocompleteInfo.append(" + mod + ".autoComp)"
      
      #debug(autocompleteString)
      
      #exec(autocompleteString)
      
  #setup COLOR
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
      

    
    
  promptColor = colorMap[colors['default']][colors['white']]
  completeColor = colorMap[colors['magenta']][colors['white']]
  highlightColor = colorMap[colors['magenta']][colors['white']]
  outputColor = colorMap[colors['default']][colors['white']]
  errorColor = colorMap[colors['white']][colors['red']]
  menuColor = colorMap[colors['blue']][colors['white']]
  topColor = colorMap[colors['default']][colors['white']]
  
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
  global outputStart
  global outPutScreen #used to ctrl which screen is active
  global outputData #   only used to init new bash session
  global renderedData #init as well...
  global slaves #bash std out err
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
  
  outPutScreen = len(outputData)
  #init new bash session
  if len(outputData) <= outPutScreen:
    termSize = stdscr.getmaxyx()
    debug("NEW bash session")
    outputData.append([])
    renderedData.append([])
    #kick off shell thread (the middle bash part)
    masterNew, slaveNew = pty.openpty()
    masters.append(masterNew)
    slaves.append(slaveNew)
    #open new virt term
    newScreen = pyte.Screen(termSize[1], termSize[0] - 2)
    #debug("80 : " + str(termSize[1]))
    screens.append(newScreen)
    streams.append(pyte.ByteStream(screens[-1]))
    
    #wait for tty to be ready
    time.sleep(.02)
    #try to a connect over socket
    bashThreads.append(threading.Thread(target=bashScreenRef))
    bashThreads[-1].start()
    
    bashRun(initCMD)
    c = 'KEY_RESIZE' #force resize
    forceWhileLoop = True



def main():

  global outputStart
  global outPutScreen #used to ctrl which screen is active
  global outputData #   only used to init new bash session
  global renderedData #init as well...
  global slaves #bash std out err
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
  
  termSize = stdscr.getmaxyx()
  oldTermSize = termSize
  TryAutocomplete = False
  MENU_CAN_RUN = ""
  #TODO update maxInputSize on resize...
  maxInputSize = termSize[1] - 5
  inputline = termSize[0] - 1
  
  
  #setup outputSpace
  outputStart = termSize[0] - 4
  
  
  #setup init V-term
  debug(str((termSize[1], termSize[0] - 2)))
  newScreen = pyte.Screen(termSize[1], termSize[0] - 2)
  #newScreen.set_margins(termSize[0] - 2, termSize[1])
  newScreen.set_margins(termSize[0] - 2, termSize[1]/2)
  #newScreen.alignment_display()
  #debug("80 : " + str(termSize[1]))
  
  screens.append(newScreen)
  streams.append(pyte.ByteStream(screens[-1]))
  
  
  #setup colors n stuff
  emptyLine = ""
  for jojo in range(0, termSize[1]):
    emptyLine = emptyLine + " "
  
  
  
  #setup input prompt
  #stdscr.move(inputline, 0)
  #stdscr.addstr(promptTxt,curses.color_pair(promptColor))
  #stdscr.refresh()

  

  #check for chroot/systemd-machine running bashServer.py with /tmp shared(connections are made via sockets)
  #OS_LIST = bashServerList()
  #newChroot = False

  #set input focus (bash or janit) 
  InputFocus = "janit"
  
  #mouse stuff
  mouseEvent = []
  clickTime = time.time()
  selectionMode = False
  
  #setup vars for main loop
  commandText = ""
  displayText = ""
  
  commandSentence = ""
  curses.noecho()
  
  canComplete = []
  inputOffset = 0
  level = 1
  forceWhileLoop = True
  c = "KEY_RESIZE"
  rawC = ""
  firstRun = True
  
  
  #kick off shell thread (the middle bash part)
  bashThreads = []
  
  #for ubuntu use
  #bashThreads.append(threading.Thread(target=bashScreenRef, kwargs={"nativeBash": False, "OS": 'ubuntu'}))
  #for native OS
  bashThreads.append(threading.Thread(target=bashScreenRef))
  bashThreads[-1].start()
  
  debug("INIT: " +initCMD)
  #test the bash shit..
  bashRun(initCMD)
  
  #wait for tty to be ready and run cmd
  
  time.sleep(.02)
  
  #done setting shit up. This is the main loop
  while RUNNING:
    try:
      debug('tick')
      
      # get keyboard input, returns -1 if none available (forceWhileLoop set to true will let you set c manually) 
      if not forceWhileLoop:
        try:
          if not TTYReady:
            TTYReady = True
            #run a good update
            updateDisplay(rerender=True)
          #c = stdscr.getkey()
          #c = sys.stdin.read(1)
          rawC = sys.stdin.buffer.peek()
          c = sys.stdin.read(1)
        except Exception:
          debug("Error reading from term")
          #try again
          continue
      else:
        forceWhileLoop = False
        rawC = ""
        
      TryAutocomplete = False #only set to try when tab is pressed

      ####################remap keys... ################
      #Mostly cuz I had to move away from curses (Cannot get keys on a diff thread than the one that draws)
      
      
      if len(c) < len(rawC) and not firstRun:
        #clear read buffer
        sys.stdin.read(len(rawC) - len(c))
        
        #look for shit
        #          Ctrl + Right
        if rawC == b'\x1b[1;5C':
          c = "kRIT5"

        #            Ctrl + Left
        elif rawC == b'\x1b[1;5D':
          c = "kLFT5"
         
        #            Ctrl + up
        elif rawC == b'\x1b[1;5A':
          c = "kUP5"
          
        #            Ctrl + Down
        elif rawC == b'\x1b[1;5B':
          c = "kDN5"
          
        #            right
        elif rawC == b'\x1bOC':
          c = "KEY_RIGHT"
          
        #            left
        elif rawC == b'\x1bOD':
          c = "KEY_LEFT"
          
        #            up
        elif rawC == b'\x1bOA':
          c = "KEY_UP"
          
        #            down
        elif rawC == b'\x1bOB':
          c = "KEY_DOWN"
          
        #            Delete
        elif rawC == b'\x1b[3~':
          c = "KEY_DC"
          
        #            Shift + Tab
        elif rawC == b'\x1b[Z':
          c = "KEY_BTAB"
          
        #            Alt + .
        elif rawC == b'\x1b.':
          c = "altDot"
          
        #            Ctrl + Left
        elif rawC == b'\x1b[1;5D':
          c = "kLFT5"
          
        #            Ctrl + Left
        elif rawC == b'\x1b[1;5D':
          c = "kLFT5"
        elif rawC.startswith(b'\x1b[<0;'):
          strsplit = str(rawC).split(';')
          x = strsplit[-2]
          y = strsplit[-1]
          click(x=x, y=y)
          c = ""
          rawC = ""
        elif rawC.startswith(b'\x1b[<2'):
          strsplit = str(rawC).split(';')
          x = strsplit[-2]
          y = strsplit[-1]
          click(x=x, y=y, right=True) 
          c = ""
          rawC = ""
        else:
          debug("Unhandled KEY: "+ str(rawC), Level=2) #TODO don't let this happen
      else:
        #the only esc key that is one char long is... esc... :)
        if c == "\x1b":
          c = "KEY_ESC"
          
          
      #mouse input (TODO, needs redone)
      """
      if '\x1b[<' == c:
        c = ""
        debug("Mouse Event")
        nextKeys = ""
        while True:
          if nextKeys.endswith("m") or (nextKeys.endswith("M") and nextKeys.startswith("64")):
            break
          nextKeys = nextKeys + sys.stdin.read(1)
        oldData = mouseEvent
        mouseEvent = nextKeys.split("\x1b[<")
        #double click to enter text
        if str(oldData).lower() == str(mouseEvent).lower() and nextKeys.startswith("0"):
          #check how fast
          timeDiff = time.time() - clickTime
          if timeDiff < .5:
            #curses.mousemask(curses.ALL_MOUSE_EVENTS)
            debug("MouseMode set to select")
            curses.mousemask(0)
            selectionMode = True
          else:
            debug("not a double click... too slow")
        else:
          debug(str(oldData) + " != " + str(mouseEvent), Level=2)
        debug("EventInfo: " + str(mouseEvent), Level=2)
        clickTime = time.time()
      else:
        mouseEvent = []
      """
        
        
        
      #########################################################################################################
      ############KEYs are setup, rawC is input data, c is a char or a readable name like KEY_FISH#############
      #########################################################################################################
      #Resize!
      if c == 'KEY_RESIZE' or doResize:
        print("Resizing TTYs")
        TTYReady = False
        termSize = stdscr.getmaxyx()
        maxInputSize = termSize[1] - 5
        inputline = termSize[0] - 1
        outputStart = termSize[0] - 4
        #loop all screen and resize:
        for screenIndex in range(0, len(screens)):
          screens[screenIndex].resize(termSize[0] - 2, termSize[1])
          screens[screenIndex].set_margins(termSize[0] - 2, termSize[1])
          #build resize string
        #resize ttys
        vt100String = str.encode("\x1b[8;" + str(termSize[0] - 2) + ";" + str(termSize[1]) + "t") #Might not be needed
        #write resize to terms
        #tput cols; tput lines
        #I don't know if this helps at all....
        #for activeStream in streams:
          #activeStream.feed(vt100String)
          
        #send base resize CMD(bypassing the vt100String)
        for stdInThing in masters:
          winSize = struct.pack("HHHH", termSize[0] - 2, termSize[1], 0, 0)
          fcntl.ioctl(stdInThing, termios.TIOCSWINSZ, winSize)
          
        #check if resize has stopped
        try:
          pass
          #stdscr.move(inputline, 0)
        except Exception:
          #term resized too fast, try again
          forceWhileLoop = True
          continue
        
        
        InputFocus = "janit"
        forceWhileLoop = True
        c = ""
        doResize = False
        continue
      #setup outputSpace
      
      
      #change Desktops
      if WM and InputFocus == 'janit':
        if c == 'KEY_LEFT':
          setDesktop(left=True)
        elif c == 'KEY_RIGHT':
          setDesktop(right=True)
      #TODO handle key_up in menu  
      #done processing arrows
      if InputFocus == "janit" and (c == "KEY_LEFT" or c == "KEY_RIGHT" or c == "KEY_UP" or c == "KEY_DOWN"):
        c = ""
      
      
      
      #change input focus
      debug("INFO: RUN WITH c=" + c)
      if c == 'kDN5':
        InputFocus = "janit"
        #force janit to update
        forceWhileLoop = True
        c = ""
        continue
      elif c == 'kUP5':
        InputFocus = "bash"
        menuShowing = False
        #force bash up refresh
        os.write(masters[outPutScreen], " \b".encode())
        continue
      if c == "KEY_BTAB":
        c = ""
        if keyLayout == "Windows":
          #toggle InputFocus
          if InputFocus == "bash":
            InputFocus = "janit"
          else:
            InputFocus = "bash"
            menuShowing = False
            os.write(masters[outPutScreen], " \b".encode())
            
          forceWhileLoop = True
          continue

      #kRIT5 = ctrl + right
      #switch input screens
      switched = False
      if c == 'kRIT5' or (c == "KEY_RIGHT" and keyLayout == "Windows" and InputFocus == "janit") or firstRun:
        firstRun = False
        c = ""
        TTYReady = False
        outPutScreen = outPutScreen + 1
        switched = True
      if c == 'kLFT5' or (c == "KEY_LEFT" and keyLayout == "Windows" and InputFocus == "janit"):
        c = ""
        TTYReady = False
        if outPutScreen > 0:
          outPutScreen = outPutScreen - 1
          switched = True

       
      if len(outputData) <= outPutScreen:
        openTTY()
      """
      #handle chroot
      if newChroot:
        #add new screen to end of screens (this will init a new bash session)
        outPutScreen = len(outputData)
        
        
      
      #init new bash session
      if len(outputData) <= outPutScreen:
        termSize = stdscr.getmaxyx()
        debug("NEW bash session")
        outputData.append([])
        renderedData.append([])
        #kick off shell thread (the middle bash part)
        masterNew, slaveNew = pty.openpty()
        masters.append(masterNew)
        slaves.append(slaveNew)
        #open new virt term
        newScreen = pyte.Screen(termSize[1], termSize[0] - 2)
        #debug("80 : " + str(termSize[1]))
        screens.append(newScreen)
        streams.append(pyte.ByteStream(screens[-1]))
        
        #wait for tty to be ready
        time.sleep(.02)
        #try to a connect over socket
        if newChroot:
          bashThreads.append(threading.Thread(target=bashScreenRef, kwargs={"nativeBash": False, "OS": chrootOS}))
          #done adding new chroot
          newChroot = False
        #just open host bash
        else:
          bashThreads.append(threading.Thread(target=bashScreenRef))
        bashThreads[-1].start()
        
        bashRun(initCMD)
        c = 'KEY_RESIZE' #force resize
        forceWhileLoop = True
        continue
        """
        
      if switched:
        #force update
        os.write(masters[outPutScreen], " \b".encode())
        #updateDisplay(rerender = True)
        #c = 'KEY_RESIZE' #force resize
        c = ""
        forceWhileLoop = True
        continue

      debug("screen: " + str(outPutScreen))
          
      #capture mouse input if we entered anything normal  
      if selectionMode and len(c) == 1:
        curses.mousemask(curses.ALL_MOUSE_EVENTS)
        debug("Set mouseMode to click interface")
      
      #handle mouseEvent
      if c == "" and mouseEvent != []:
        pass#TODO
        #CLICK_MAP = [[(1,2),(1,4), 'toggleMenu']]
        #check if click is in range
        #read tag and do something. 
        
        
      ###################################################################
      ##############bash mode.. pipe shit to bash########################
      ###################################################################
      if InputFocus == "bash":
         
        #esc blocks next key input BUG
        #if rawC == "\x1b":
        if c == "CTRL_C":
          rawC = b'\003'
        if c == "CTRL_Z":
          rawC = b'\003'
        
        if type(rawC) == bytes:
          os.write(masters[outPutScreen], rawC)
        elif type(rawC) == str:
          os.write(masters[outPutScreen], rawC.encode())
        else:
          debug("info: " + str(type(rawC)), Level=1)

      ########################################################################
      ############################time for janit##############################
      ########################################################################
      if InputFocus == "janit" or forceWhileLoop:
        
        #Catch/handle ctrl + ]
        c_clean = str(c.encode("utf8"))[2:-1]
        if c_clean == "\\x1d":
          #debug(c.encode("utf8"), Level=2)
          continue
        
        
        ##########################run command!! :) #############################
        if c == '\r': #fuck \r... \n???
          menuShowing = False
          #add new line to ouput if no text was entered
          if commandText.strip() == "":
            InputFocus = "bash"
            if keyLayout == "Linux":
              os.write(slaves[outPutScreen], "\nCtrl + ↓\n to swich back to menu".encode())
              os.write(masters[outPutScreen], "\n".encode())
            elif keyLayout == "Windows":
              os.write(slaves[outPutScreen], "\nShift + Tab\n to swich back to menu".encode())
              os.write(masters[outPutScreen], "\n".encode())       
            continue
          
          lowerCMD = commandText.split(" ")[0].lower()
          enteredCMD = commandText.split(" ")[0]
          #check if we need to change the string case
          if (lowerCMD in lowerImportedCMD) and not (enteredCMD in importedCMD):
            for cmd in importedCMD:
              if lowerCMD == cmd.lower():
                enteredCMD = cmd
                break
            
          if enteredCMD in importedCMD:
            importedDef = enteredCMD
            argz = commandText.split(" ")[1:]
            debug("cmdDef: " + importedDef)
            debug("argz: " +str(argz))
            threading.Thread(target=runInThread, args=(importedDef,argz,)).start()
            
            """
            for bashOut in globals()[importedDef](argz):
              #pipe bash commands to active bash session
              bashOut = bashOut + '\n'
              os.write(masters[outPutScreen], bashOut.encode())
              debug("WOOOOWW" + str(bashOut), Level=2)
            #exec(commandText.split(" ")[0] + "()")
            """
          
          """if commandText in OS_LIST:
            #we need to run code higher in the epic loop... set a trigger var and force the loop. 
            newChroot = True
            chrootOS = commandText
            commandText = ""
            c = ""
            forceWhileLoop = True
            continue"""
          #check if this is an ssh command
          if commandText in tabSSH():
            threading.Thread(target=runInThread, args=("ssh",commandText,)).start()
            #ssh(commandText)
          
          #check if we should exit
          if commandText == "exit":
            #this will let the threads kill themselfs. 
            RUNNING = False
            for bash in masters:
              os.write(bash, "exit\n".encode())


          if commandText.startswith("\\"):
            #setup lowercase list
            lowerWindows = [x.lower() for x in openWindows]
            #if commandText.lower() in lowerWindows: #openWindows is updated in displayCore.py
              #debug("TRY windowActive Oh...", Level=2)
              #setActiveWindow(commandText)
            #else:
            for windowIndexer in range (0, len(openWindows)):
              #setup lower name to compare
              winName = lowerWindows[windowIndexer][1:]
              if winName in commandText.lower():
                debug("TRY windowActive", Level=2)
                #Used mixed case (upper and lower) to switch window
                setActiveWindow(openWindows[windowIndexer][1:])
            #for winName in lowerWindows:
              #winName = winName[1:]
              #if winName in commandText:
                #setActiveWindow(winName)
          
          #if we enter done... reset target shit
          if commandText == 'done':
            objectOfAttention = []
            menuFilter = menuFilter = ["Applications", ""]
            updateDisplay(rerender = True, interfaceOnly=True)
          
          if commandText == 'next' or commandText == 'previous' or commandText == 'back':
            
            #find current target
            currentFile = ""
            for obj in objectOfAttention:
              if obj[0] == "FILE":
                currentFile = obj[1]
            
            
            if currentFile != "":
              #get new file
              if commandText == 'previous' or commandText == 'back':
                newFile = findAlike(currentFile, direction='back')
              else:
                newFile = findAlike(currentFile)
              debug(newFile)
              
            #update target
            for obj in objectOfAttention:
              if obj[1] == currentFile:
                obj[1] = newFile
                
            #reset stuff and fouce update
            commandText = ""
            #updateDisplay(interfaceOnly=True, rerender = True)
            c = ""
            forceWhileLoop = True
            continue
          
          
          if MENU_CAN_RUN:
            #parse options
            #Hack support for %U and %u (treat like %f)
            MENU_CAN_RUN = MENU_CAN_RUN.replace('%U', '%f')
            MENU_CAN_RUN = MENU_CAN_RUN.replace('%u', '%f')
            MENU_CAN_RUN = MENU_CAN_RUN.replace('%F', '%f')
            
            #%f (single file)
            if '%f' in MENU_CAN_RUN:
              for attention in objectOfAttention:
                if attention[0] == "FILE":
                  MENU_CAN_RUN = MENU_CAN_RUN.replace("%f", "'" + attention[1] + "'")
            
            debug("running Menu cmd " + MENU_CAN_RUN)
            #cut off unhandled % things
            MENU_CAN_RUN = MENU_CAN_RUN.split("%")[0]
            #print("# " + MENU_CAN_RUN)
            bashRun(MENU_CAN_RUN + ' &')
          else:
            understand(commandText)
            debug("command: " + commandText.replace("\n", ""))
          commandText = ""
          c = ""

            
        #catch tab (for autocompleteInfo)
        if c == "\t":
          if commandText == "":
            #updateDisplay(toggleMenu=True, interfaceOnly=True, rerender = True)
            menuShowing = not menuShowing
            debug('menu toggled')
          else:
            TryAutocomplete = True
          c = ''
        #handle backspace
        if c == "\x7f":
          #debug("BACKSPACE>>>>>>>>>>>")
          deletedKey = ""
          #don't delete the prompt :)
          if commandText == "":
            continue
          if inputOffset == 0:
            deletedKey = commandText[-1]
            commandText = commandText[:-1]
          else:
            deletedKey = commandText[inputOffset -1]
            commandText = commandText[:inputOffset-1] + commandText[inputOffset:]
          
          #update dispaly on multi line input
          if deletedKey == "\n":
            #we need to update the middle text as well..
            updateDisplay(interfaceOnly=False)
          #reset c so we don't add it to the command
          c = ""
        
        #handle left
        if c == "KEY_LEFT":
          #don't let you left key off the screen :)
          if abs(inputOffset) < len(commandText) and inputOffset <= 0:
            inputOffset = inputOffset - 1
          c = ""

        #handle key right   
        if c == "KEY_RIGHT":
          #only alow moving right if we have already moved left :)
          if inputOffset < 0:
            inputOffset = inputOffset + 1
          c = ""
          
        if c == "KEY_ESC":
          c = ""
          objectOfAttention = []
          menuFilter = menuFilter = ["Applications", ""]
        #find index to write this to the screen:
        promptIndex = len(promptTxt)


        #check if char in not a single char
        #if len(c) > 1:
          #debug("Warning: Unhandled curses string: '" + c + "'")
          #c = ""
        
        #add char to commandText 
        if inputOffset == 0:
          commandText = commandText + c
        else:
          if c != "":
            commandText = commandText[:inputOffset] + c + commandText[inputOffset:]
        
        
        #rename ~ to real path
        if commandText == "~":
          commandText = os.path.expanduser("~") + "/"
        if commandText == "./":
          commandText = os.getcwd() + "/"
          



        #command text is half setup... 
        
        #find what to autocomplete
        autocomplete = []
        
        #if no target yet
        if len(objectOfAttention) == 0:
          if commandText.startswith("/") or commandText.startswith("./") or commandText.startswith("~"):
            #lets autocomplete a file Yo
            autocomplete = findFiles(commandText)
        #find autocompleGrids #TODO this looks old and unused...
        
        #find autocomplete options
        #reset stuff
        canComplete = []
        
        
        #if we are finding a window
        completeOnlyPartPath = False
        possibleWindows = []
        searchName = commandText[1:].lower()
        if commandText.startswith("\\"):
          #setup lowercase list
          lowerWindows = [x.lower() for x in openWindows]
          if commandText.endswith(":"):
            #commandText = commandText[:-1]
            completeOnlyPartPath = True
            searchName = searchName[:-1]
          for win in lowerWindows:
            if searchName in win:
              if  win.startswith("\\" + searchName):
                if not completeOnlyPartPath:
                  possibleWindows.append(commandText + win[len(commandText):])
              else:
                possibleWindows.append(commandText + ":" + win[1:])
                
        
        #find word we are entering atm
        #for files just autocomp all of commandText
        if commandText.startswith("/"):
          lastWord = commandText
        #for other commands... strip off categories and autocomp what is left. 
        else:
          lastWord = commandText
          for cat in mainMenuCategoriesNameArr:
            if lastWord.startswith(cat):
              lastWord = lastWord[len(cat)+1:]
              break
          
        debug("lastWord: " + lastWord)
        
        #call external autocomplete
        tmpCMD = commandText.split(" ")[0].strip()
        tmpArgs = " ".join(commandText.split(" ")[1:])
        #debug(str(tmpArgs), Level=2)
        if len(commandText.split(" ")) > 1 and tmpCMD.lower() in lowerImportedCMD:
          #check if we have a tab function
          mightHave = "tab_" + tmpCMD.lower()
          if mightHave in importedCMD:
            
            ###Add try
            try:
              tabData = globals()[mightHave](tmpArgs)
            except Exception as e:
              debug("Error running : " + mightHave + "(" + str(tmpArgs) + ") " + str(repr(e)), Level=3)
              tabData = ""
            #debug(str(tabData), Level=3)
            #debug("README: " + str(tabData), Level=2)
            if isinstance(tabData, str):
              autocomplete = autocomplete + [tabData]
            elif isinstance(tabData, list):
              autocomplete = autocomplete + tabData
              
        
        ####################################################################
        ####################Setup what we can autoComp######################
        ####################################################################
        autocomplete = autocomplete + menuAutoComp 
        
        #add categories/Desktop Entrys to auto complete
        autocomplete = autocomplete + mainMenuCatList
        autocomplete = autocomplete + list(desktopApplications.keys())
        
        #add importedCMD to auto complete
        autocomplete = autocomplete + importedCMD
        
        #add open windows
        autocomplete = autocomplete + possibleWindows #openWindows
        
        #add SSH
        autocomplete = autocomplete + tabSSH()
        
        #don't care about case
        allLower = [x.lower() for x in autocomplete]
        #loop what we can autocomplete and filter by commandText (autocomplete -> canComplete)
        canComplete = []
        for possibilityIndex in range(0, len(allLower)):
          if allLower[possibilityIndex].startswith(lastWord.lower()) and lastWord != "": 
            thisThing = [promptIndex + len(commandText) - len(lastWord), autocomplete[possibilityIndex]]
            if thisThing not in canComplete:
              canComplete.append(thisThing)
          ####needs cleaned
          if commandSentence != "":
            if allLower[possibilityIndex].startswith(lastWord.lower()):
              canComplete.append([promptIndex + len(commandText) - len(lastWord), autocomplete[possibilityIndex]])
            else:
              canComplete.append([promptIndex + len(commandText + " "), autocomplete[possibilityIndex]])
        #debug("canComplete " +  str(canComplete),Level=3)
        

        
        ##READ canComplete and append to command Text
        #try a part autoComplete
        #debug("TheBug: " + str(TryAutocomplete) + " " + str(len(canComplete)) ,Level=3)
        commandTextLower = commandText.lower()
        
        #setup tryComplete with chars in common
        tryComplete = []
        if TryAutocomplete and len(canComplete) >= 1:
          needsAdded = ""
          #if we have more than one, find common chars
          if len(canComplete) > 1:
            common = ""
            testText = canComplete[0][1]
            foundDifference = False
            for tmpIndex in range(0, len(testText)):
              #debug("index: "+ str(tmpIndex), Level=3)
              for testItem in canComplete:
                #check size:
                if len(testItem[1]) <= tmpIndex:
                  foundDifference = True
                  break
                #check char
                if testItem[1][tmpIndex] != testText[tmpIndex]:
                  foundDifference = True
                  break
              if foundDifference:
                break
              common = common + testText[tmpIndex]
              #overwite canComplete with common text
              tryComplete = [[canComplete[0][0], common]]
              #debug("less Fuck",Level=3)
          else:
            tryComplete = canComplete
            #debug("Fuck",Level=3)
            
          #debug("tryComplete " + str(tryComplete),Level=3)
          #debug("COMMON: " + common, Level=2)
          
          if tryComplete != []:
            for char in tryComplete[0][1].split(commandTextLower)[-1]:
              testingFor = needsAdded.lower() + char.lower()
              for completeOption in tryComplete:
                thisOptionsText = completeOption[1]
                #thisOptionsText = thisOptionsText.split(commandText)[-1]
                thisOptionsText = thisOptionsText[len(commandText):]
                #debug("if: " + thisOptionsText + " startswith " + testingFor, Level=2)
                if thisOptionsText.lower().startswith(testingFor):
                  needsAdded = needsAdded + char
                  #debug("needsAdded: " + needsAdded, Level=2)
                else:
                  break

            #we have needsAdded setup now...
            if needsAdded != "":
              if inputOffset == 0:
                if commandText == lastWord:
                  commandText = commandText + needsAdded
                else:
                  commandText = commandText[:len(lastWord)*-1] + needsAdded 
              else:
                if c != "":
                  #TODO having an inputOffset will not work for tab-complete
                  commandText = commandText[:inputOffset] + needsAdded + commandText[inputOffset:]
              debug("GOOD STUFF: " + needsAdded)
          
        

        #commandText is setup and tabbed...

        
        #update menu display
        #check if we have a valid categorie in buffer
        knownCat = ""
        foundCommands = ""
        desktopApplications
        applicationCategories
        
        
        #check for a valid command
        #strip off categories
        tmpText = commandText
        for cat in mainMenuCategoriesNameArr:
          if tmpText.startswith(cat):
            tmpText = tmpText[len(cat)+1:]
            break
        tmpText = tmpText.strip()
        #tmpText has the categorie removed
        for appName in list(desktopApplications.keys()):
          if tmpText.lower() == appName.lower():
            foundCommands = appName

        
        #reset MENU_CAN_RUN if it was set before
        if not foundCommands and MENU_CAN_RUN:
          MENU_CAN_RUN = ""
        

        #show menu filtered by a categorie
        lowerCatList = [x.lower() for x in mainMenuCatList]
        if commandText.split(" ")[0].strip().lower() in lowerCatList and not foundCommands:
          debug("Found menu categorie")
          textToShow = commandText.split(" ")[0].strip().lower()
          textToShow = textToShow[0].upper() + textToShow[1:]
          menuFilter = ["Applications", textToShow]
          menuShowing = True
          updateDisplay(interfaceOnly=True, rerender = True)
        #show menu for found command
        elif foundCommands:
          menuFilter = ["Applications", foundCommands]
          menuShowing = True
          MENU_CAN_RUN = desktopApplications[foundCommands]['Exec']
          debug("Found menu Command: " + MENU_CAN_RUN)
          updateDisplay(interfaceOnly=True, rerender = True)
        #show apps menu
        elif menuShowing and menuFilter[0] == 'Applications':
          menuFilter = ["Applications", ""]
          updateDisplay(interfaceOnly=True, rerender = True)
        #hell if I know
        elif menuShowing and menuFilter[0] == 'Type':
          updateDisplay(interfaceOnly=True, rerender = True)
          
      
        updateDisplay()
        #stdscr.refresh()
    #hanle ctrl+c
    except KeyboardInterrupt:
      debug("ctrlc")
      c = 'CTRL_C'
      forceWhileLoop = True

  #MAIN LOOP OVER
  #cleanly exit
  for bash in masters:
    #TODO, encode <ctrl-a>#<end>\nexit
    #for better bash exit
    os.write(bash, "exit\n".encode())




#################Done Defining################
#################Start console################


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

stdscr = curses.initscr()
stdscr.keypad(1)


#setup mouse events TESTING remove 'False'
if WM and False: #mouse input is not done
  curses.mousemask(curses.ALL_MOUSE_EVENTS)

loadUserConfig()
loadDesktopEntrys()
initCon()

#don't exit nice :)
main()

#try to exit clean
try:
  main()
except BaseException as e:
  debug(repr(e))
  time.sleep(0.1)
  curses.endwin()
#curses.wrapper(main)
    
    
    
time.sleep(0.1)
curses.endwin()
sys.exit()

