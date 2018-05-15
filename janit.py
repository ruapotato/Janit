#!/usr/bin/python3
import curses,readchar, time,os,sys,threading, subprocess,tty, pty, re, random, pyte, termios, struct, fcntl, importlib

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


#Types atm:
#menu: loads .desktop apps
#serial: parse commands for serial switch interface
role = ["menu", "serial"]
initCMD = ""
keyLayout = 'Linux'
importedSerial = {}

importedCMD = []
inputIndex = (0,0)


#debug settings
debugging = False
CriticalDebug = True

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
      

def bashRun(cmd):
  cmd = cmd + "\n"
  os.write(masters[outPutScreen], cmd.encode())
  #for byte in cmd + "\n":
    #os.write(master, bytes(byte, 'utf-8'))



#run command in a thread
def runInThread(function, args):
  try:
    for bashOut in globals()[function](args):
      #pipe bash commands to active bash session
      bashOut = bashOut + '\n'
      os.write(masters[outPutScreen], bashOut.encode())
      debug("Piping: " + str(bashOut))
  except Exception as e:
    debug("Error running: " + function + "(" + str(args) + ") " + str(repr(e)), Level=2)

  
def getMimeType(fileName):
  command = "file --mime-type '" + fileName + "'"
  output = subprocess.getoutput(command)
  if ": " in output:
    return output.split(": ")[-1]
  else:
    return ""

def debug(error, newLine='\n', Level=1):
  global debugging
  global CriticalDebug
  
  critBug = Level > 1
  critBug = critBug and CriticalDebug
  
  if debugging or critBug:
    debugLog = open('/tmp/janitDebug.txt', 'a+')
    debugLog.write(str(error) + newLine)
    debugLog.close()

        
      
def loadDesktopEntrys():
  
  #first find all the .desktops
  paths = ["/usr/share/applications/", "~/.local/share/applications/"]
  #paths = ["~/.local/share/applications/"]
  desktopEntrysFiles = []
  for path in paths:
    path = os.path.expanduser(path)
    walk = list(os.walk(path))

    for entry in walk[0][-1]:
      desktopEntrysFiles.append(path + entry)
      
  for fullPath in desktopEntrysFiles:
    #skip non .desktops
    if not fullPath.endswith(".desktop"):
      continue
    fh = open(fullPath)
    tmpEntry = {}
    
    #read lines from file into tmpEntry
    desktopFileList = fh.readlines()
    for line in desktopFileList:
      #TODO add support for multi entry .desktop files
      if line.startswith("[") and line != desktopFileList[0]:
        debug("Failed to load: " + line)
        break #before we overwrite the right values ;)
      #skip bad lines/first line
      if "=" in line:
        tmpEntry[line.split('=')[0]] = " ".join(line.split('=')[1:]).strip()
      
    if tmpEntry != {}:
      #check tmpEntry has what we need
      keys = list(tmpEntry.keys())
      if 'Type' in keys and 'Name' in keys and 'Exec' in keys:
        nameFixed = tmpEntry['Name'].replace("\xad", "")
        #check if this is a app
        if tmpEntry['Type'] == 'Application':
          #setup min info
          desktopApplications[nameFixed] = {'Exec': tmpEntry['Exec']}
          #add Categories if available
          if 'Categories' in keys:
            desktopApplications[nameFixed]['Categories'] = tmpEntry['Categories'].strip(";").split(";")
            #add new categories to known categories
            for cat in desktopApplications[nameFixed]['Categories']:
              if cat not in list(applicationCategories.keys()):
                applicationCategories[cat] = [nameFixed]
              else:
                if nameFixed not in applicationCategories[cat]:
                  applicationCategories[cat].append(nameFixed)
          #add comment if available
          if 'Comment' in keys:
            desktopApplications[nameFixed]['Comment'] = tmpEntry['Comment']
          
          #setup MimeType per app
          if 'MimeType' in keys:
            foundMimes = tmpEntry['MimeType'].strip(";").split(";")
            desktopApplications[nameFixed]['MimeType'] = foundMimes
            for mime in foundMimes:
              if mime not in list(applicationByType.keys()):
                applicationByType[mime] = [nameFixed]
              elif nameFixed not in applicationByType[mime]:
                applicationByType[mime].append(nameFixed)
          else:
            desktopApplications[nameFixed]['MimeType'] = []
            
  #we hand a list of all desktop entrys... Lets load them in mem
  #debug(desktopApplications)
  debug(applicationByType)
  #debug(applicationCategories)

def mkconfig():
  configFolder = os.path.expanduser("~/.janit/")
  
  #make folder ~/.janit
  if not os.path.isdir(configFolder):
    os.makedirs(configFolder)
  
  #TODO chmod 600 this file (We don't want any user except current user to write to config) 
  #write default config:
  config = "initCMD=ls -al\nrole=menu\n"
  with open(configFolder+"janit.cfg", "w+") as newConfigFile:
    newConfigFile.write(config)
    
    
  

def loadUserConfig(Failed=False):
  
  #Shit we will load into 
  global role
  global initCMD
  global keyLayout
  global importedSerial
  
  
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
        
      #load Key layout
      elif configLine.startswith("windows_controles=True"):
        keyLayout = "Windows"
        
      #load serial connections
      #serial:Switch 1:1:115200
      if configLine.startswith("serial"):
        splitSerialConfig = configLine.split(":")
        readableName = splitSerialConfig[1]
        port = splitSerialConfig[2]
        speed = splitSerialConfig[3]
        importedSerial[readableName] = [port, speed]
        
        
      debug(configLine)
  else:
    
    #No config file... Let's make one
    mkconfig()
    #only try to make a config file one time.
    if Failed:
      print("Crit Error loading config")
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

def print(text, std='out', append=False, screen='current'):
  pass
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
  
def drawMenuPart(leftSide, rightSide, leftSideLine=0):
  global outputStart
  global inputData
  global menuShowing
  global menuFilter
  global objectOfAttention
  global menuAutoComp
  global botLine
  global drawLevel
  global menuLenIndex
  global skipLines
  global renderedData
  global outPutScreen
  
  menuAutoComp = rightSide
  debug("Filter: " + str(menuFilter))
  #debug("menuAutoComp: " + str(menuAutoComp))
  termSize = stdscr.getmaxyx()
  yx = stdscr.getyx()
  

  #setup emptyLine
  emptyLine = ""
  for jojo in range(0, termSize[1]):
    emptyLine = emptyLine + " "
  maxLen = outputStart
  appList = rightSide
  
  placeHolder = ""
  
  if len(leftSide) == 1:
    for shitIDontNeed in leftSide[0]:
      placeHolder = placeHolder + " "


  #setup size of menu
  if len(appList) >  maxLen:
    menuSize = maxLen
  else:
    menuSize = len(appList) 

  #find place to print categorie
  rootMenuLine = leftSideLine


  #find longest word
  longest = 0
  for menuItem in appList:
    if len(menuItem) > longest:
      longest = len(menuItem) 

  #find longest left Side thing
  leftSideSize = 0
  leftSideBigName = ""
  for item in leftSide:
    if len(item) > leftSideSize:
      leftSideSize = len(item)
      leftSideBigName = item
    
  """
  menuBase = ""
  minSize = len(leftSideBigName + " ") + longest
  #don't shrink menu bash 1/2
  if int(termSize[1]/2) > minSize:
    minSize = int(termSize[1]/2)
    
  for i in range(0, len(leftSideBigName + " ") + minSize):
    if len(menuBase) >= 5:
      break
    menuBase = menuBase + " "
  """
  
  #menuFilter[1]
  drawMainMenu = ""
  adjustedIndex = 0
          
          
  for menuLenIndex in range(0, menuSize + 1):
    drawIndex = botLine-drawLevel-menuLenIndex
    if drawIndex > termSize[0] -2 or drawIndex < 3:
      #this is bad...
      time.sleep(.0001) #I don't know why we need to sleep... 
      return
    try:
      stdscr.move(drawIndex, 0)
      #debug("NOT :) Crit error drawing menu at index: " + str(drawIndex), Level=2)
    except Exception:
      debug("Crit error moving to index: " + str(drawIndex), Level=2)
      continue
    #draw base
    try:
      stdscr.addstr(emptyLine,curses.color_pair(menuColor))
    except Exception:
      debug("Crit error drawing menu at index: " + str(drawIndex), Level=2)
      return
    #draw text
    stdscr.move(drawIndex, 0)
    
    #mark term space used
    skipLines.append(drawIndex)
    try:
      renderedData[outPutScreen][drawIndex] = []
    except Exception:
      pass
    
    
    if len(leftSide) == 1:
      if adjustedIndex == rootMenuLine:
        drawMainMenu = leftSideBigName
      else:
        drawMainMenu = placeHolder
    elif adjustedIndex < len(leftSide):
      drawMainMenu = leftSide[adjustedIndex]
    try:
      menuText = drawMainMenu + " " + appList[adjustedIndex]
    except Exception:
      continue
    stdscr.addstr(menuText,curses.color_pair(menuColor))
    adjustedIndex = adjustedIndex + 1

def updateDisplay(**kwargs):
  global screenThread
  global callBackDisplay
  global displayCallbackArgs
  
  if screenThread == "":
    #kick of thread for the first time
    debug("New displayThread", Level=-1)
    screenThread = threading.Thread(target=updateDisplayCore, kwargs=(kwargs))
    screenThread.start()
    return
  
  #check if we are still running a update
  if not screenThread.isAlive():
    debug("New displayThread", Level=-1)
    screenThread = threading.Thread(target=updateDisplayCore, kwargs=(kwargs))
    screenThread.start()
  else:
    #Tell current thread to call itself back
    if displayCallbackArgs != {}:
      for key in kwargs:
        if key not in displayCallbackArgs.keys():
          displayCallbackArgs[key] = kwargs[key]
    displayCallbackArgs = kwargs #TODO add append new args as we go..
    callBackDisplay = True
    debug("Skipped updateDisplay!... callback setup", Level=-1)
    
    

  
  
#setting interfaceOnly to true will only update the menu. Not the bash session.
#callback is only used if updateDisplay is called before update is done
def updateDisplayCore(pop=False, rerender=False, std='out', interfaceOnly=False, callback=False, showAutoComplete=True, age=0):
  global outputData
  global renderedData
  global outPutScreen
  global outputStart
  global inputData
  global menuShowing
  global menuFilter
  global objectOfAttention
  global MENU_CAN_RUN
  global screens
  global TTYReady
  global inputIndex
  global canComplete
  global callBackDisplay
  global displayCallbackArgs
  global skipLines
  global botLine
  global drawLevel
  global menuLenIndex
  global drawing
  global commandText
  global promptIndex
  global maxInputSize
  global inputline
  global inputOffset
  global doResize
  global oldTermSize
  global termSize
  global promptTxt
  
  
  if drawing:
    debug("Critical Error, Some other display thread running 1231")
    return
  drawing = True
  
  
  
  if callback:
    displayCallbackArgs = {}
  
  debug("CALLED UPDATE")
    
  
  #This works.... but is slow and could be better
  #It changes global doResize which is handled in main()... at some point
  termSize = stdscr.getmaxyx()
  if oldTermSize != termSize:
    doResize = True
    debug("Setup Resize call")
    stdscr.clear()
    curses.resizeterm(termSize[0], termSize[1])
  #update oldTermSize  
  oldTermSize = termSize
  
  
  yx = stdscr.getyx()

  if pop:
    inputData.pop(-1)
  
  
  if rerender == True:
    renderedData[outPutScreen] = []
  
  

  #setup emptyLine
  emptyLine = ""
  for jojo in range(0, termSize[1]):
    emptyLine = emptyLine + " "
  

    
  #level of printing
  drawLevel = 0
  maxLevel = termSize[0] - 5
  botLine = outputStart + 2
  
  
  ##########display input line
  stdscr.move(inputline, 0)
  stdscr.addstr(promptTxt,curses.color_pair(promptColor))
  
  displayText = ""
  for lineIndex in range(0, int(len(commandText) / maxInputSize) + 1):
    debug("Index: " + str(lineIndex))
    displayText = displayText + commandText[(lineIndex -1 )* maxInputSize:lineIndex * maxInputSize] + "\n"
  
  displayText = displayText + commandText[lineIndex* maxInputSize:]
  displayText = displayText.strip('\n')


  #find len to end of prompt from command
  deadSpace = termSize[1] - promptIndex - len(displayText.split("\n")[-1]) - 1
  #create spaces to dispaly for empty space to the end of the prompt
  deadSpaceText = ""
  for yoyoGEEEE in range(0, deadSpace):
    deadSpaceText = deadSpaceText + " "
    
  #adjust inputline (if we have a long input line)
  adjustedInputLine = inputline - len(displayText.split("\n")) + 1
  
  level = 1

  #write command to prompt
  for line in displayText.split("\n"):
    try:
      #FIXING... TODO WORKING
      stdscr.move(adjustedInputLine, promptIndex)
      stdscr.addstr(line + deadSpaceText,curses.color_pair(promptColor))
      adjustedInputLine = adjustedInputLine + 1
    except Exception as e:
      #something went wrong drawing
      continue
    
  #update InputIndex
  inputIndex = (inputline, promptIndex + len(displayText.split("\n")[-1]) + inputOffset)
  
  
  #########display autocomp
  if not showAutoComplete or canComplete == [] or InputFocus == "bash":
    skipLines = []
  else:
    skipLines = []
    #debug("FUCK " + str(canComplete), Level=2)
    maxLevel = termSize[0] - 5
    botLine = outputStart + 2
    #debug(outputStart, Level=2)
    #debug(maxLevel, Level=2)
    #debug(canComplete, Level=2)
    for autocomp in canComplete:
      index = autocomp[0]
      text = autocomp[1]
      
      #trim text if it is too big 
      if len(text) > termSize[1] - promptIndex:
        #cut down to term size
        text = text[-termSize[1] + promptIndex:]
        #add ... to start
        #text = "..." + text[3:]
        
      #text = "placeHolder"
      #draw 
      stdscr.move(botLine-drawLevel,0)
      stdscr.addstr(emptyLine,curses.color_pair(completeColor))
      stdscr.move(botLine-drawLevel,index)
      stdscr.addstr(text,curses.color_pair(completeColor))
      #make as skip...
      skipLines.append(botLine-drawLevel)
      #update renderedData if we can...
      try:
        renderedData[outPutScreen][botLine-drawLevel] = []
      except Exception:
        pass
      drawLevel = drawLevel + 1
      if drawLevel > maxLevel:
        break
      
      
  #########display menu if needed
  if menuShowing:
    #setup menubackgound
    """
    menuBase = ""
    for potato in range(0, int(termSize[1]/2)):
      menuBase = menuBase + " "
    """
    #if ... show default Applications
    if menuFilter[0] == 'Applications':
      if menuFilter[1] == "":
        menuSize = len(mainMenuCategories)
        for menuLenIndex in range(0, menuSize):
          drawIndex = botLine-drawLevel-menuLenIndex
          if drawIndex < 1:
            break
          #TODO fix this crash right...
          try:
            stdscr.move(drawIndex, 0)
          except Exception:
            debug("Critical Error debug info <drawIndex>: " + str(drawIndex), Level=2)
            continue
          #draw base
          stdscr.addstr(emptyLine,curses.color_pair(menuColor))
          #draw text
          stdscr.move(drawIndex, 0)
          #adjustedIndex = abs((outputStart - menuSize) - drawIndex)
          #debug(adjustedIndex)
          stdscr.addstr(list(mainMenuCategories[menuLenIndex].keys())[0],curses.color_pair(menuColor))
          
          #mark term space used
          skipLines.append(drawIndex)
          try:
            renderedData[outPutScreen][drawIndex] = []
          except Exception:
            pass
    
    
      elif menuFilter[1] in mainMenuCatList:
        categoriesToShow = []
        appList = []
        for tmpCat in mainMenuCategories:
          if list(tmpCat.keys())[0] == menuFilter[1]:
            #debug("Yo: " + str(tmpCat[menuFilter[1]]))
            categoriesToShow = categoriesToShow + (tmpCat[menuFilter[1]])
            
        for knownCategorie in categoriesToShow: 
          if knownCategorie in applicationCategories:
            appList = appList + applicationCategories[knownCategorie]
        #appList "should" have a list of apps of type Application. and be of a categorie in categoriesToShow
        maxLen = outputStart
        
        x = 0
        rootMenuLine = 0
        for findLineIndex in mainMenuCategories:
          if list(findLineIndex.keys())[0] == menuFilter[1]:
            rootMenuLine = x
            break
          x = x + 1
        rootMenuLine = len(mainMenuCategories) - rootMenuLine
        rootMenuLine = outputStart - rootMenuLine
        
        drawMenuPart([menuFilter[1]],appList, leftSideLine=rootMenuLine)

        
      elif menuFilter[1] in list(desktopApplications.keys()):
        menuSize = len(mainMenuCategories)
        if MENU_CAN_RUN != "":
          #draw text
          stdscr.move(botLine-drawLevel, 0)
          stdscr.addstr(MENU_CAN_RUN,curses.color_pair(menuColor))
          
          #mark term space used
          skipLines.append(botLine-drawLevel)
          try:
            renderedData[outPutScreen][botLine-drawLevel] = []
          except Exception:
            pass
    
    elif menuFilter[0] == 'Type':
      #check if we have a app that can handle whatever type.
      name = "Error: "
      appList = [menuFilter[1]]
      if menuFilter[1] in list(applicationByType.keys()):
        appList = applicationByType[menuFilter[1]]
        name = [menuFilter[1]]
      
      drawMenuPart(name, appList)



  #########################MAIN STDOUT
  printing = True
  textIndex = -1
  #lineIndex = outputStart
  screenOffset = outputStart
  inputDataMaxIndex = outputStart - len(inputData)
  
  screenWeDisplayed = [[]]
  useBlankSpace = False
  lines = termSize[0] - 2
  rows = termSize[1]
  
  #print bash stuff
  #debug( str(len(outputData[outPutScreen][-1])), Level=2)
  try:
    if outputData[outPutScreen] != "" and renderedData[outPutScreen] != outputData[outPutScreen] and TTYReady and (not interfaceOnly or rerender):
      #oldData = readScreen()
      #debug(oldData, Level=2)
      for l in range(0, lines):
        screenWeDisplayed.append([])
        if l+1 in skipLines:
          continue
        useBlankSpace = False
        #if screenSize passes buffer size
        if l > len(outputData[outPutScreen]):
          useBlankSpace = True
        r=0
        for r in range(0,rows):
          if r > len(outputData[outPutScreen][l]):
            useBlankSpace = True
          #stdscr.move(l+1, r)
          
          if not useBlankSpace:
            char = outputData[outPutScreen][l][r].data
            bgColor = outputData[outPutScreen][l][r].bg ##TODO support this.. curses color_pairs kinda suck
            fgColor = outputData[outPutScreen][l][r].fg
            bold = outputData[outPutScreen][l][r].bold
          else:
            char = " "
            bgColor = "white" ##TODO support this.. curses color_pairs kinda suck
            fgColor = "default"
            bold = False
            
          #build clean dispaly data
          cleanDic = {}
          cleanDic['char'] = char
          cleanDic['bgColor'] = bgColor
          cleanDic['fgColor'] = fgColor
          cleanDic['bold'] = bold
          
          
          screenWeDisplayed[l].append(cleanDic)
          #list might be a diff size
          try:
            renderedChar = renderedData[outPutScreen][l][r]['char']
            renderedBgColor = renderedData[outPutScreen][l][r]['bgColor']
            renderedFgColor = renderedData[outPutScreen][l][r]['fgColor']
            renderedBold = renderedData[outPutScreen][l][r]['bold']
            
            
          except Exception:
            renderedChar = ""
          
          #Skip if drawn before
          if char == renderedChar and bold == renderedBold and bgColor == renderedBgColor and fgColor == renderedFgColor:
              
            #debug("hmmm: " +str(l) + ":" + str(r) + " '" + str(renderedChar) + "' == '" + str(char) + "'", Level=2)
            continue

          #if fgColor == 'default':
            #stdscr.addstr(l+1, r, char,curses.color_pair(outputColor))
            #fgColor = 'black'
          if fgColor not in colors.keys():
            fgColor = 'default'
          if bgColor not in colors.keys():
            bgColor = 'default'
          if bgColor == 'white':
            bgColor = 'default'
          #only let default + default get called 
          if bgColor != 'default' and fgColor == 'default':
            bgColor = 'white'
          #elif fgColor != 'default' and bgColor == 'default':
            #fgColor = 'white'
          #if bgColor == 'default':
            #bgColor = 'white'
          #if fgColor == 'default' and BLACKTERM:
            #fgColor = 'white'

          #debug("Debug: " + str(colorMap) + "\nindex: " + str(colors[fgColor]) + ":" + str(colors[bgColor]), Level=2)
          #charColor = colorMap[0][4]
          if fgColor != 'default' and bgColor == 'default':
            charColor = defaultColorMap[colors[fgColor] + 1]
            #debug("WTF: " + str(defaultColorMap[colors[fgColor]]) + fgColor, Level=2)
          elif  bgColor == 'default' and fgColor == 'default':
            charColor = defaultColorMap[0]
          else:
            charColor = colorMap[colors[bgColor]][colors[fgColor]]
          #charColor = 1
          #if charColor != 0:
            #debug("Yo trying to draw screen \nfg: " + fgColor + "\nbg: " + bgColor + "\nIntex:" + str(charColor) , Level=2)
          stdscr.addstr(l+1, r, char,curses.color_pair(charColor))

          #else:
            #stdscr.addstr(l+1, r, char,curses.color_pair(errorColor))
            #debug("Critical Error trying to draw screen \nfg: " + fgColor + "\nbg: " + bgColor + "\nIntex:" + str(colorMap) , Level=2)
          #except Exception:
            #debug("Fucked up code" , Level=2)
            #renderedData[outPutScreen] = []
            
          
      #save updated display
      renderedData[outPutScreen] = screenWeDisplayed
  except Exception as e:
    debug("failed to update bashscreen", Level=2)
      
  
  #push update
  #stdscr.refresh()
  
  
  #display top bar
  focusName = ""
  secondaryAtribute = ""
  topbarDisplay = ""
  if len(objectOfAttention) > 1:
    #first target
    focusName = objectOfAttention[0][1]
    secondaryAtribute = ""
    for obj in objectOfAttention:
      if obj[1] == focusName:
        secondaryAtribute = secondaryAtribute + obj[0] + ' '
    


  #TODO limit stringToDisplay to term size
  else:
    focusName = "none"
    secondaryAtribute = ""
  #try reading form outPutScreen #TODO just check if screens[outPutScreen] is ready
  try:
    debug("###############: " + str(screens[outPutScreen].report_device_attributes()))
  except Exception:
    debug("Screen not ready...", Level=2)
    return
  rawTopbar = " + Target: " + focusName + " " + secondaryAtribute
  #find number of unused spaces (for nice clean output) 
  numberFree = termSize[1] - len(rawTopbar)
  emptyPart = ""
  if numberFree < 0:
    focusName = focusName[abs(numberFree):]
    emptyPart = ""
  else:
    for fishMan in range(0, numberFree):
      emptyPart = emptyPart + " "
  
  topbarDisplay = str(outPutScreen) + "| " + "Target: " + focusName + " " + emptyPart + secondaryAtribute

  #draw bar
  stdscr.move(0, 0)
  stdscr.addstr(topbarDisplay,curses.color_pair(topColor))
  
  
  
    
  
  
    
  #move back and update
  
  if InputFocus == 'bash':
    #update cursor
    try:
      stdscr.move(screens[outPutScreen].cursor.y + 1, screens[outPutScreen].cursor.x)
    except Exception:
      debug("Critical Error updating cursor.", Level=2)
      debug((screens[outPutScreen].cursor.y + 1, screens[outPutScreen].cursor.x), Level=2)
  else:
    try:
      stdscr.move(*inputIndex)
    except Exception:
      pass
  
  
  stdscr.refresh()
  drawing = False
  #check if we already have more data to update
  #sleep for 1frame
  time.sleep(1/60)
  if callBackDisplay:
    if age > 100:
      debug("DisplayThread too old.. restarting", Level=2)
      return
    callBackDisplay = False
    debug("Returning display callback", Level=-1)
    displayCallbackArgs['callback'] = True
    displayCallbackArgs['age'] = age + 1
    #debug(displayCallbackArgs, Level=2)
    updateDisplayCore(**displayCallbackArgs)
  else:
    debug("Display Updated. Exiting", Level=-1)
    return
    

#returns a list of autocomplete that work
def readCompleteGrid(completeGrids, commandText):
  debug("CompleteGridsLoaded: " + str(completeGrids))
  commandText = commandText.strip()
  suggestions = []
  fullText = ""
  #[{"cmd":  ["tell", "tell me about the file", ""]}] 
  #find agr level/tag(cmd,arg1,arg2,etc):
  levelTag = ""
  argLevel = len(commandText.split(" ")) -1
  splitCMD = commandText.split(" ")
  if argLevel == 0:
    levelTag = "cmd"
  elif argLevel > 0:
    argTag = "arg" + str(argLevel)
    
  #debug("_____________________" + commandText + "___________________")
  #loop the completeGrid group
  
  for completeGrid in completeGrids:
    for completeGroup in completeGrid:
      keepGoing = True
      rejectLevel = -1
      #check if this Group works
      for completeLine in completeGroup:

        #get tag and level of completeLine
        completeTag = list(completeLine.keys())[0]
        if completeTag == "cmd":
          completeLevel = 0
        else:
          completeLevel = int(completeTag.split("arg")[-1])
      
        command = completeLine[completeTag][0]
        if completeLevel -1  > argLevel:
          continue
        #should we even try?
        if rejectLevel != -1:
          if rejectLevel != completeLevel:
            continue
        

        if completeLevel > argLevel:
          #suggestions (the next thing you can enter)
          suggestions.append(list(completeLine.values())[0][-2])
          #debug("sug: " + str(completeLine))
        elif command == splitCMD[completeLevel]:
          #part is completely entered
          fullText = fullText + list(completeLine.values())[0][-1] + " "
          #debug("full: " + str(completeLine))
        elif command.startswith(splitCMD[completeLevel]):
          if splitCMD[completeLevel] == "":
            suggestions.append(list(completeLine.values())[0][-2])
          else:
            suggestions.append(list(completeLine.values())[0][-1])
          #debug("auto: " + str(completeLine))
          if list(completeLine.keys())[0] == "cmd":
            keepGoing = False
        else:
          #debug("reject: " + str(completeLine))
          rejectLevel = completeLevel
          #if cmd is rejected don't keep processing 
          if list(completeLine.keys())[0] == "cmd":
            keepGoing = False

      #check if we should keep going
      if not keepGoing:
        break

      
  #clean up fullText
  fullText = fullText.strip()
  #remove suggestions if need be
  if fullText == "":
    suggestions = suggestions[:1]
  debug([fullText, suggestions])
  return (fullText, suggestions)
    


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

  #run command from imported file
  """
  splitCMD = someCMD.split(" ")
  functionName = splitCMD[0]
  args = splitCMD[1:]
  bashCode = ""

  #bad hack...
  fileTarget = objectOfAttention[-1][-1]
  debug("filename: " + fileTarget)
  bashCode = getattr(globals()[functionName], functionName)(fileTarget,  args)
  #exec(outputLoop)
  #print(bashCode)
  bashRun(bashCode)
  debug("BASHCODE: " + str(bashCode))
  
  return

  #deprecated
  try:
    exec(someCMD)
  except BaseException as e:
    debug(str(e))
  """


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
  global TTYReady
  global forceWhileLoop
  global c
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

  

  #set input focus (bash or janit) 
  InputFocus = "janit"
  
  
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
  
  #kick off shell thread (the middle bash part)
  bashThreads = []
  bashThreads.append(threading.Thread(target=bashScreenRef))
  bashThreads[-1].start()
  
  debug("INIT: " +initCMD)
  #test the bash shit..
  bashRun(initCMD)
  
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
          c = readchar.readkey()
        except Exception:
          debug("Error reading from term")
          #try again
          continue
      else:
        forceWhileLoop = False
        
      TryAutocomplete = False #only set to try when tab is pressed

      ####################remap keys... ################Mostly cuz I had to move away from curses to handle 
      #keys... (Cannot get keys on a diff thread than the one that draws) #########################
      
      if c == '\x1b[1':
        #read in the next KEY
        tmpC = readchar.readkey()
        
        #TODO else forceWhileLoop
        #try to
        if tmpC == ";":
          #read next key
          tmpC = tmpC + readchar.readkey()
          #shift tab
          if tmpC.endswith('Z'):
            c = 'KEY_BTAB'
            debug("BTAB>>>>>>>>>>>>>>>>")
          #handle arrow keys
          elif tmpC.endswith(';5'):
            tmpC = tmpC + readchar.readkey()
            if tmpC.endswith('C'):
              c = "kRIT5"
            elif tmpC.endswith('D'):
              c = 'kLFT5'
            elif tmpC.endswith('A'):
              c = 'kUP5'
            elif tmpC.endswith('B'):
              c = "kDN5"
            else:
              debug("Unhandled KEY: "+ str(tmpC), Level=2) #TODO don't let this happen
            #debug("Mapped KEY: : "+ str(c), Level=2)
        else:
          debug("Unhandled KEY: "+ str(tmpC), Level=2) #TODO don't let this happen
            
      if c == '\x1b[Z':  
        c = 'KEY_BTAB'
        debug("New KEY: " + str(c))
  
        
      #Resize!
      if c == 'KEY_RESIZE' or doResize:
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
        vt100String = str.encode("\x1b[8;" + str(termSize[0] - 2) + ";" + str(termSize[1]) + "t")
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
      
      
      
      #change input focus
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
      if keyLayout == "Windows":
        if c == "KEY_BTAB":
          #toggle InputFocus
          if InputFocus == "bash":
            InputFocus = "janit"
          else:
            InputFocus = "bash"
            menuShowing = False
            os.write(masters[outPutScreen], " \b".encode())
            
          forceWhileLoop = True
          c = ""
          continue

      #kRIT5 = ctrl + right
      #switch input screens
      switched = False
      if c == 'kRIT5' or (c == "KEY_RIGHT" and keyLayout == "Windows" and InputFocus == "janit"):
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
        
        bashThreads.append(threading.Thread(target=bashScreenRef))
        bashThreads[-1].start()
        
        bashRun(initCMD)
        c = 'KEY_RESIZE' #force resize
        forceWhileLoop = True
        continue
        
        
      if switched:
        #force update

        os.write(masters[outPutScreen], " \b".encode())
        #updateDisplay(rerender = True)
        c = 'KEY_RESIZE' #force resize
        forceWhileLoop = True
        continue

      debug("screen: " + str(outPutScreen))
          
          
      ##############bash mode.. pipe shit to bash########################
      if InputFocus == "bash":
        #update cursor
        char = ""
        if len(c) == 1:
          char = c
        elif c == '^?':
          c = '\b'
        #Delete key
        elif c == 'KEY_DC':
          for i in '\x1b[3~':
            os.write(masters[outPutScreen], i.encode())
          c =""
        #Shift + tab
        #handle diff based on keyLayout
        elif c == 'KEY_BTAB':
          if keyLayout == "Linux":
            for i in '\x1b[Z':
              os.write(masters[outPutScreen], i.encode())
            c =""
          #For Windows over puTTY shift + tab to switch input
          elif keyLayout == "Widnows":
            pass

        elif c == 'KEY_TAB':
          c = '\t'
        elif c == "KEY_DOWN":
          for i in '\x1b[B':
            os.write(masters[outPutScreen], i.encode())
          c = ""
        elif c == "KEY_UP":
          for i in '\x1b[A':
            os.write(masters[outPutScreen], i.encode())
          c = ""
        elif c == "KEY_RIGHT":
          for i in '\x1b[C':
            os.write(masters[outPutScreen], i.encode())
          c = ""
        elif c == "KEY_LEFT":
          for i in '\x1b[D':
            os.write(masters[outPutScreen], i.encode())
          c = ''
        elif c == "kUP5":
          c = '\v'
        elif c == "CTRL_C":
          c = '\003'
        else:
          debug("unhandled bash event: " + str(c))
        
        debug(str(outPutScreen) + "new INPUT: " + str(c))
        os.write(masters[outPutScreen], c.encode())
        


        
      #################################time for janit#########################
      if InputFocus == "janit" or forceWhileLoop:
        
        #Catch/handle ctrl + ]
        c_clean = str(c.encode("utf8"))[2:-1]
        if c_clean == "\\x1d":
          #debug(c.encode("utf8"), Level=2)
          continue
        
        
        ##########################run command!! :) #############################
        if c == '\r':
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
          
          
          if commandText.split(" ")[0] in importedCMD:
            importedDef = commandText.split(" ")[0]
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
          
          #check if we should exit
          if commandText == "exit":
            #this will let the threads kill themselfs. 
            RUNNING = False
            for bash in masters:
              os.write(bash, "exit\n".encode())

          #check if we should parse serial command for the raspberry Pi
          #also setup initCMD to ouput menu
          #EX: initCMD=clear; echo -e 'Enter port#\nShift+Tab to switch between menu/console\nctrl + left/right to switch console session\n\n1: Switch1\n2: Switch2\n3: Switch3\n4: ...'

          #if role == "serial":
            #if commandText.isdigit():
              #bashCommand = "miniterm.py /dev/ttyUSB" + str(int(commandText) -1) + " 115200"
              #bashRun(bashCommand)
          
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
            print("# " + MENU_CAN_RUN)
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
        debug("YYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYYY YO: " + c)
        if c == "\x7f":
          debug("BACKSPACE>>>>>>>>>>>")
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
          
        #find index to write this to the screen:
        promptIndex = len(promptTxt)


        #check if char in not a single char
        if len(c) > 1:
          debug("Warning: Unhandled curses string: '" + c + "'")
          c = ""
        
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
        #if no target yet
        relevantCompleteGrid = []
        
        if len(objectOfAttention) == 0:
          if commandText.startswith("/") or commandText.startswith("./") or commandText.startswith("~"):
            #lets autocomplete a file Yo
            autocomplete = findFiles(commandText)
        #find autocompleGrids #TODO this looks old and unused...
        else:
          typeName = objectOfAttention[0][0]
          for completeGrid in autocompleteInfo:
            if completeGrid[0] == typeName:
              relevantCompleteGrid.append(completeGrid[1:])
          if len(relevantCompleteGrid) > 0:
            #get autocomplete data!!!!! :)
            commandSentence, autocomplete = readCompleteGrid(relevantCompleteGrid, commandText)

        
        #find autocomplete options
        #reset stuff
        canComplete = []
        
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
        
        if len(commandText.split(" ")) > 1 and tmpCMD in importedCMD:
          #check if we have a tab function
          mightHave = "tab_" + tmpCMD
          if mightHave in importedCMD:
            ###Add try
            try:
              tabData = globals()[mightHave](tmpArgs)
            except Exception as e:
              debug("Error running: " + mightHave + "(" + str(tmpArgs) + ") " + str(repr(e)), Level=2)
              tabData = ""

            #debug("README: " + str(tabData), Level=2)
            if isinstance(tabData, str):
              autocomplete = autocomplete + [tabData]
            elif isinstance(tabData, list):
              autocomplete = autocomplete + tabData
        ####################Setup what we can autoComp######################
        autocomplete = autocomplete + menuAutoComp 
        
        #add categories/Desktop Entrys to auto complete
        autocomplete = autocomplete + mainMenuCatList
        autocomplete = autocomplete + list(desktopApplications.keys())
        
        #add importedCMD to auto complete
        autocomplete = autocomplete + importedCMD
        
        #loop what we can autocomplete and filter by commandText (autocomplete -> canComplete)
        for possibility in autocomplete:
          if possibility.startswith(lastWord) and lastWord != "": 
            thisThing = [promptIndex + len(commandText) - len(lastWord), possibility]
            if thisThing not in canComplete:
              canComplete.append(thisThing)
          if commandSentence != "":
            if possibility.startswith(lastWord):
              canComplete.append([promptIndex + len(commandText) - len(lastWord), possibility])
            else:
              canComplete.append([promptIndex + len(commandText + " "), possibility])
        debug(canComplete)
        

        
        ##READ canComplete and append to command Text
        #try a part autoComplete
        if TryAutocomplete and len(canComplete) >= 1:
          sameness = ""
          for char in canComplete[0][1].split(commandText)[-1]:
            charInAll = True
            testingFor = sameness + char
            for completeOption in canComplete:
              thisOptionsText = completeOption[1]
              thisOptionsText = thisOptionsText.split(commandText)[-1]
              if not thisOptionsText.startswith(testingFor):
                charInAll = False
                break
            if charInAll:
              sameness = sameness + char
          #we have sameness setup now...
          if sameness != "":
            if inputOffset == 0:
              if commandText == lastWord:
                commandText = commandText + sameness
              else:
                commandText = commandText[:len(lastWord)*-1] + sameness 
            else:
              if c != "":
                #TODO having an inputOffset will not work for tab-complete
                commandText = commandText[:inputOffset] + sameness + commandText[inputOffset:]
            debug("GOOD STUFF: " + sameness)
        
        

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
          if tmpText == appName:
            foundCommands = tmpText

        
        #reset MENU_CAN_RUN if it was set before
        if not foundCommands and MENU_CAN_RUN:
          MENU_CAN_RUN = ""
        

        #show menu filtered by a categorie
        if commandText.split(" ")[0].strip() in mainMenuCatList and not foundCommands:
          debug("Found menu categorie")
          menuFilter = ["Applications", commandText.split(" ")[0].strip()]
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



loadUserConfig()
loadDesktopEntrys()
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
  modFile = scriptPath + '/plugins/' + mod + ".py"
  script = ""
  for pythonLine in open(modFile).readlines():
    script = script + pythonLine
    if pythonLine.strip().startswith('def'):
      defName = pythonLine.split('def')[-1].split('(')[0].strip()
      if defName.startswith("_"):
        continue
      importedCMD.append(defName)
      debug('imported: ' + str(importedCMD))
      
  exec(script)
  
stdscr = curses.initscr()
stdscr.keypad(1)


initCon()

#don't exit nice :)
main()

#try to exit clean
try:
  main()
except BaseException as e:
  debug(repr(e))
  curses.endwin()
#curses.wrapper(main)
    
    
    
    
curses.endwin()
sys.exit()

