highlights = []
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
  global highlights
  menuAutoComp = rightSide
  debug("Filter: " + str(menuFilter))
  #debug("menuAutoComp: " + str(menuAutoComp))
  termSize = vtSize()
  #yx = stdscr.getyx()
  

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
      vtMove(drawIndex, 0)
      #debug("NOT :) Crit error drawing menu at index: " + str(drawIndex), Level=2)
    except Exception:
      debug("Crit error moving to index: " + str(drawIndex), Level=2)
      continue
    #draw base
    try:
      vtWrite(colorAsVT('white','blue',False) + emptyLine)
      #stdscr.addstr(emptyLine,curses.color_pair(menuColor))
    except Exception:
      debug("Crit error drawing menu at index: " + str(drawIndex), Level=2)
      return
    #draw text
    vtMove(drawIndex, 0)
    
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
    vtWrite(colorAsVT('white','blue',False) + menuText)
    #stdscr.addstr(menuText,curses.color_pair(menuColor))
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
    else:
      displayCallbackArgs = kwargs #TODO add append new args as we go..
    callBackDisplay = True
    debug("Skipped updateDisplay!... callback setup " + str(list(displayCallbackArgs.keys())), Level=1)
    
    

  
  
#setting interfaceOnly to true will only update the menu. Not the bash session.
#callback is only used if updateDisplay is called before update is done
#rerender resets displayed buffer (forcing all chars to have changed) 
#interfaceOnly skips updating stdout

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
  global role
  global openWindows
  global WM
  global CLICK_MAP
  global forceWhileLoop
  global c
  global renderWhere
  global nonActiveTTY
  
  newClickMap = []
  
  if drawing:
    debug("Critical Error, Some other display thread running", Level=2)
    return
  drawing = True
  
  
  
  if callback:
    displayCallbackArgs = {}
  
  debug("CALLED UPDATE")
  vtSaveCursor()
  vtCursorOff()
  #This works.... but is slow and could be better
  #It changes global doResize which is handled in main()... at some point
  termSize = vtSize()
  #if oldTermSize != termSize:
    #doResize = True
    #debug("Setup Resize call")
    #vtClear()
    #curses.resizeterm(termSize[0], termSize[1])
    #inputline = termSize[0] - 1
    #forceWhileLoop = True
    #c= "KEY_RESIZE"
  #update oldTermSize  
  oldTermSize = termSize
  
  
  #yx = stdscr.getyx()

  if pop:
    inputData.pop(-1)
  
  if rerender == True and len(renderedData) > outPutScreen:
    pass
    #renderedData[outPutScreen] = []
  
  

  #setup emptyLine
  emptyLine = ""
  for jojo in range(0, termSize[1]):
    emptyLine = emptyLine + " "
  

    
  #level of printing
  drawLevel = 0
  maxLevel = termSize[0] - 5
  botLine = outputStart + 2
  
  
  ##########display input line
  #stdscr.move(inputline, 0)
  vtMove(inputline,0)
  vtWrite(colorAsVT('white','black',False) + promptTxt)
  #stdscr.addstr(promptTxt,curses.color_pair(promptColor))
  #make menu clickable
  newClickMap.append([(inputline, 0), (inputline, 3), "toggleMenu"])
  
  displayText = ""
  for lineIndex in range(0, int(len(commandText) / maxInputSize) + 1):
    #debug("Index: " + str(lineIndex))
    displayText = displayText + commandText[(lineIndex -1 )* maxInputSize:lineIndex * maxInputSize] + "\n"

      
  
  displayText = displayText + commandText[lineIndex* maxInputSize:]
  displayText = displayText.strip('\n')


  #find len to end of prompt from command
  deadSpace = termSize[1] - promptIndex - len(displayText.split("\n")[-1]) - 1
  #create spaces to dispaly for empty space to the end of the prompt
  deadSpaceText = ""
  for yoyoGEEEE in range(0, deadSpace + 1):
    deadSpaceText = deadSpaceText + " "
    
    
  #add desktopSwitcher to end of deadSpace
  if WM:
    try:
      desktopSwitcher = getDesktopString()
      #desktopSwitcher =  getWindows()[2]
      deadSpaceText = deadSpaceText[:-len(desktopSwitcher)] + desktopSwitcher
    except Exception as E:
      WM = False
      debug("\nError loading window manager, Disabling. ", Level=3)
      debug("Try: sudo pip3 install ewmh\n", Level=3)
    
  #adjust inputline (if we have a long input line)
  adjustedInputLine = inputline - len(displayText.split("\n")) + 1
  
  level = 1

  #write command to prompt
  for line in displayText.split("\n"):
    try:
      #FIXING... TODO WORKING
      vtMove(adjustedInputLine, promptIndex)
      #stdscr.move(adjustedInputLine, promptIndex)
      vtWrite(line + deadSpaceText)
      #stdscr.addstr(line + deadSpaceText,curses.color_pair(promptColor))
      adjustedInputLine = adjustedInputLine + 1
    except Exception as e:
      #something went wrong drawing
      continue
    
  #update InputIndex
  inputIndex = (inputline, promptIndex + len(displayText.split("\n")[-1]) + inputOffset)
  
  
  
  
  
  #############display top bar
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
    focusName = ""
    secondaryAtribute = ""
  #try reading form outPutScreen #TODO just check if screens[outPutScreen] is ready
  try:
    debug("###############: " + str(dir(screens[outPutScreen]))) #TODO create less spam (in log) for test
  except Exception:
    debug("Screen not ready...", Level=2)
    TTYReady = False
    rerender = False
    drawing = False
    return
    
  displayRaw = str(outPutScreen) + "|" + focusName + " " + secondaryAtribute + " "
  #find number of unused spaces (for nice clean output) 
  numberFree = termSize[1] - len(displayRaw)
  emptyPart = ""
  if numberFree < 0:
    focusName = focusName[abs(numberFree):]
    emptyPart = ""
  else:
    for fishMan in range(0, numberFree):
      emptyPart = emptyPart + " "
  
  
  #############display open winodws
  if role == "menu":
    windowSwitcherMaxSize = len(emptyPart)
    try:
      windowList = getWindows()
    except Exception:
      windowList = []
    if len(windowList) == 0:
        windowList =['']
    windowNameDisplaySize = int(windowSwitcherMaxSize/len(windowList))
    winodwListDisplayText = ""
    
    #put window data in global var
    openWindows = []
    for winName in windowList:
      openWindows.append("\\"+winName)

    #TODO keep track of where shit is: newClickMap.append([(inputline, 0), (inputline, 3), "toggleMenu"])
    #try to display the text wihtout going over windowSwitcherMaxSize
    if windowNameDisplaySize >= 1:
      for windowsIndex in range(0, len(windowList)):
        toAdd = ""
        if len(windowList[windowsIndex]) + 1 > windowNameDisplaySize:
          if windowNameDisplaySize > 2:
            toAdd = "\\" + windowList[windowsIndex][:windowNameDisplaySize -3] + ". "
          else:
            toAdd = "\\" + windowList[windowsIndex][:windowNameDisplaySize -1] + " "
        else:
          toAdd = "\\" + windowList[windowsIndex][:windowNameDisplaySize] + " "
        
        winodwListDisplayText = winodwListDisplayText + toAdd
        
      #set emptyPart to winodwListDisplayText.. but keep the end of emptyPart...
      if len(emptyPart) > len(winodwListDisplayText):
        emptyPart = winodwListDisplayText + emptyPart[len(winodwListDisplayText):]
      else:
        emptyPart = winodwListDisplayText
        
  #topbarDisplay = displayRaw + emptyPart 
  topbarDisplay = displayRaw + emptyPart 
  #draw bar
  vtMove(0,0)
  vtWrite(topbarDisplay)
  #stdscr.move(0, 0)
  #stdscr.addstr(topbarDisplay,curses.color_pair(topColor))
  
  
  
  
  
  
  
  
  
  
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
      vtMove(botLine-drawLevel,0)
      vtWrite(colorAsVT('white','magenta',False) + emptyLine)
      #stdscr.addstr(emptyLine,curses.color_pair(completeColor))
      vtMove(botLine-drawLevel,index)
      vtWrite(text)
      #stdscr.addstr(text,curses.color_pair(completeColor))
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
            vtMove(drawIndex, 0)
          except Exception:
            debug("Critical Error debug info <drawIndex>: " + str(drawIndex), Level=2)
            continue
          #draw base
          vtWrite(colorAsVT('white','blue',False) + emptyLine)
          #stdscr.addstr(emptyLine,curses.color_pair(menuColor))
          #draw text
          vtMove(drawIndex, 0)
          #adjustedIndex = abs((outputStart - menuSize) - drawIndex)
          #debug(adjustedIndex)
          vtWrite(list(mainMenuCategories[menuLenIndex].keys())[0])
          #stdscr.addstr(list(mainMenuCategories[menuLenIndex].keys())[0],curses.color_pair(menuColor))
          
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
          vtMove(botLine-drawLevel, 0)
          vtWrite(MENU_CAN_RUN)
          #stdscr.addstr(MENU_CAN_RUN,curses.color_pair(menuColor))
          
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


  CLICK_MAP = newClickMap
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
  
  #used for non active ttys
  lastUsedInactiveColor = "magenta"
  colorOrder = ['blue','red','green','magenta']
  tmpColor = lastUsedInactiveColor
  #####################################################
  ############### Print Bash Stuff ####################
  #####################################################

  
  #renderwhere example:
  #[[screen1, startLine, startcol, numLines, numCol],
  #[screen2, startLine, startcol, numLines, numCol]]
  vtLines = [''] * termSize[0]
  for part in renderWhere:
    active = part[0] == outPutScreen
    debug("Render " + str(part) + " active=" + str(active), Level=1)
    
    try:
      #lol
      #debug(str(part[0]) + " " + str(len(outputData)), Level=2)
      if len(outputData) < int(part[0]) - 1:
        debug('TTYs not ready...', Level=2)
        TTYReady = False
        rerender = False
        drawing = False
        return
      if (outputData[part[0]] != "" and TTYReady and not interfaceOnly) or rerender:
      #if (outputData[outPutScreen] != "" and renderedData[outPutScreen] != outputData[outPutScreen] and TTYReady and not interfaceOnly) or rerender:
        #oldData = readScreen()
        
        for l in range(part[1], part[1] + part[3]):
          relativeLine = l - part[1]
          screenWeDisplayed.append([])
          if l+1 in skipLines:
            continue
          useBlankSpace = False
          r=0
          lineVT = ""
          lastUsedColor = {}
          
          for r in range(part[2], part[2] + part[4]):
            relativeCol = r - part[2]
            if not useBlankSpace:
              char = outputData[part[0]][relativeLine][relativeCol].data
              bgColor = outputData[part[0]][relativeLine][relativeCol].bg ##TODO support this.. curses color_pairs kinda suck
              fgColor = outputData[part[0]][relativeLine][relativeCol].fg
              bold = outputData[part[0]][relativeLine][relativeCol].bold
            else:
              char = " "
              bgColor = "white" ##TODO support this.. curses color_pairs kinda suck
              fgColor = "default"
              bold = False
            
            #swich colors if tty is not active
            if not active:
              #find next color to use 
              if colorOrder.index(lastUsedInactiveColor) + 1 >= len(colorOrder):
                bgColor = colorOrder[0]
              else:
                bgColor = colorOrder[colorOrder.index(lastUsedInactiveColor) + 1]
              #bgColor = "blue"
              tmpColor = bgColor
              fgColor = "white"  
              
            #build clean dispaly data
            cleanDic = {}
            cleanDic['char'] = char
            cleanDic['bgColor'] = bgColor
            cleanDic['fgColor'] = fgColor
            cleanDic['bold'] = bold
            
            
            screenWeDisplayed[relativeLine].append(cleanDic)
            #list might be a diff size
            try:
              renderedChar = renderedData[part[0]][l][r]['char']
              renderedBgColor = renderedData[part[0]][l][r]['bgColor']
              renderedFgColor = renderedData[part[0]][l][r]['fgColor']
              renderedBold = renderedData[part[0]][l][r]['bold']
              
              
            except Exception:
              renderedChar = ""
            
            #Skip if drawn before TODO
            """
            if not rerender:
              if char == renderedChar and bold == renderedBold and bgColor == renderedBgColor and fgColor == renderedFgColor:
                #debug("hmmm: " +str(l) + ":" + str(r) + " '" + str(renderedChar) + "' == '" + str(char) + "'", Level=2)
                #str(time.localtime()
                continue
            """
            
            #if fgColor == 'default':
              #stdscr.addstr(l+1, r, char,curses.color_pair(outputColor))
              #fgColor = 'black'

            

            if not lastUsedColor == cleanDic:
              vtLines[l] = vtLines[l] + colorAsVT(cleanDic['fgColor'],cleanDic['bgColor'],cleanDic['bold'])
              lastUsedColor = cleanDic
            
            vtLines[l] = vtLines[l] + char
            #lineVT = lineVT + char
        
        for lineIndex in range(0, len(vtLines)):
          vtMove(lineIndex + 1, 0)
          vtWrite(vtLines[lineIndex])
            
        #save updated display
        #TODO this need updated
        #renderedData[part[0]] = screenWeDisplayed
      else:
        debug("Skipping update", Level=2)
      lastUsedInactiveColor = tmpColor
    except Exception as e:
      debug("failed to update bashscreen\n" + str(e), Level=2)
      TTYReady = False
      drawing = False
      #callback 
      #time.sleep(.1)
      callBackDisplay = False
      debug("Returning display callback", Level=-1)
      displayCallbackArgs['callback'] = True
      displayCallbackArgs['age'] = age + 1
      displayCallbackArgs['rerender'] = True
      #debug(displayCallbackArgs, Level=2)
      debug("Retrying update...", Level=2)
      updateDisplayCore(**displayCallbackArgs)
      
      
      #updateDisplay(locals())
      #raise(e)
    
  
  
  
  #update highlights
  for highlight in highlights:
    #[startY,startX,size]
    #text = stdscr.instr(highlight[0], highlight[1], abs(highlight[2]))
    vtMove(highlight[0], highlight[1])
    vtWrite(text)
    #stdscr.addstr(text,curses.color_pair(highlightColor))
  #push update
  #stdscr.refresh()
    
  #move back and update
  vtCursorOn()
  vtRestoreCursor()
  if InputFocus == 'bash':
    #update cursor
    offset = [0,0]
    for screenDat in renderWhere:
      if screenDat[0] == outPutScreen:
        offset[0] = screenDat[1]
        offset[1] = screenDat[2]
    try:
      vtMove(screens[outPutScreen].cursor.y + offset[0] + 1, screens[outPutScreen].cursor.x + offset[1])
    except Exception:
      debug("Critical Error updating cursor.", Level=2)
      #debug((screens[outPutScreen].cursor.y + 1, screens[outPutScreen].cursor.x), Level=2)
  else:
    try:
      #\033[<L>;<C>H
      vtMove(*inputIndex)
    except Exception:
      pass
  
  
  #stdscr.refresh()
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
    

  
  
  
def split(splitStr):
  #janit.renderWhere
  #your renderWhere is showing... lol
  #[[screen1, startLine, startcol, numLines, numCol],
  #[screen2, startLine, startcol, numLines, numCol]]
  #[[1,0,0,int((termSize[0]-2)/2),termSize[1]],
  #[0,int((termSize[0]-2)/2),0,int((termSize[0]-2)/2),termSize[1]]]
  
  #1 2/3 = split vertical 1 and 2 and horizontal with 3 on the bottom
  #space = split vertical
  #/ = split horizontal
  
  #reset last display data
  global renderWhere
  oldRender = renderWhere
  debug("Old renderWhere: " + str(oldRender), Level=1)
  renderWhere = []

  
  #in case we need to change term size
  global lastSplit  
  lastSplit = splitStr
  
  termSize = vtSize()
  
  lines,col = termSize[0]-2,termSize[1]
  
  #0 1/2 becomes [0,1,2]
  
  #positions = splitStr.replace(' ','~').replace('/','~')
  #TTYs = positions.split('~')
  #positions = "~" + positions + "~"
  
  displayLine = lines
  numberHoriz = len(splitStr.split("/"))
  horizSize = int(lines/numberHoriz)
  position = [0,0]
  for horizWin in splitStr.split("/"):
    #0 1
    numberVirt = len(horizWin.split(' '))
    virtSize = int(col/numberVirt)
    #write position
    for tty in horizWin.split(' '):
      #use tty and info
      data = [int(tty),position[0], position[1],horizSize, virtSize]
      renderWhere.append(data)
      debug("Display info: "+ str(data), Level=0)
      position[1] = position[1] + virtSize
  
    #update position
    position[0] = position[0] + horizSize
    position[1] = 0
  
  debug("Updated renderWhere: " + str(renderWhere), Level=1)

  
def vtClear():
  sys.stdout.write('\033[2J')
  sys.stdout.flush()
  
def vtMove(l,c):
  sys.stdout.write('\033[' + str(int(l) + 1) + ';' + str(int(c) + 1) + 'f')
  sys.stdout.flush()
  
def vtWrite(vt100):
  try:
    sys.stdout.write(vt100)
    sys.stdout.flush()
  except Exception as E:
    debug("failed write VT\n" + str(E), Level=2)
  
def vtSize():
  tmp = os.popen('stty size', 'r').read().split()
  return [int(tmp[0]), int(tmp[1])]
  
def vtSaveCursor():
  vtWrite('\033[s')
  
def vtRestoreCursor():
  vtWrite('\033[u')
  
def vtCursorOff():
  vtWrite('\033[?25l')
  #os.system('setterm -cursor off')
  
def vtCursorOn():
  vtWrite('\033[?25h')
  #os.system('setterm -cursor on')
  
def vtResetAll():
  vtWrite('\033c')

def colorAsVT(fg,bg,bold):
  returnVT = ""
  if bold:
    returnVT = returnVT + '\033[1m'
  else:
    returnVT = returnVT + '\033[0m\033[27m'
  
  if fg == 'black':
    returnVT = returnVT +  '\033[30m'
  if fg == 'red':
    returnVT = returnVT +  '\033[31m'
  if fg == 'green':
    returnVT = returnVT +  '\033[32m'
  if fg == 'yellow':
    returnVT = returnVT +  '\033[33m'
  if fg == 'blue':
    returnVT = returnVT +  '\033[34m'
  if fg == 'magenta':
    returnVT = returnVT +  '\033[35m'
  if fg == 'cyan':
    returnVT = returnVT +  '\033[36m'
  if fg == 'white':
    returnVT = returnVT +  '\033[37m'
  
  
  if bg == 'black':
    returnVT = returnVT +  '\033[40m'
  if bg == 'red':
    returnVT = returnVT +  '\033[41m'
  if bg == 'green':
    returnVT = returnVT +  '\033[42m'
  if bg == 'yellow':
    returnVT = returnVT +  '\033[43m'
  if bg == 'blue':
    returnVT = returnVT +  '\033[44m'
  if bg == 'magenta':
    returnVT = returnVT +  '\033[45m'
  if bg == 'cyan':
    returnVT = returnVT +  '\033[46m'
  if bg == 'white':
    returnVT = returnVT +  '\033[47m'
    
  return returnVT
