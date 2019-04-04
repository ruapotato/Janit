try:
  from ewmh import EWMH
  ewmh = EWMH()
except Exception:
  WM = False
  


#setting justInt will retirn just the int of the destkop you'er on
def getDesktopString(justInt=False):
  desktopTxt = "[_]"
  activeDesktopTxt = "[*]"
  fullText = ""
  
  #find getNumberOfDesktops
  numDesktops = ewmh.getNumberOfDesktops()
  activeDesktop = ewmh.getCurrentDesktop()
  #add support for compiz and the like
  
  if numDesktops == 1:
    #I have to calculate num_desktops via wm's "_NET_WORKAREA" and "_NET_DESKTOP_GEOMETRY" values... lame
    try:
      numDesktops = int(ewmh.getDesktopGeometry()[0]/ewmh.getWorkArea()[2])
    except Exception:
      debug("Error getting getNumberOfDesktops", Level=2)
    
  if activeDesktop == 0:
    activeDesktop = ewmh.getDesktopViewPort()[0]/ewmh.getWorkArea()[2]
  
  if justInt:
    return activeDesktop
  
  
  #debug(numDesktops, Level=2)
  for desktopIndex in range(0,numDesktops):
    if desktopIndex == activeDesktop:
      fullText = fullText + activeDesktopTxt
    else:
      fullText = fullText + desktopTxt
  return fullText


def setDesktop(right=False, left=False, desktopInt=-1):

  
  #find getNumberOfDesktops
  #numDesktops = ewmh.getNumberOfDesktops()
  #activeDesktop = ewmh.getCurrentDesktop()
  #useViewPort = False
  
  
  if right:
    #BUG ...sleep??? xdotool does not work without sleeping...
    #run xdotool
    #cmd = "FOCUSED=`xdotool getwindowfocus`; xdotool --window $FOCUSED key Control_L; xdotool key Shift_L+Control_L+Alt_L+Right; xdotool windowactivate $FOCUSED"
    #cmd = "FOCUSED=`xdotool getwindowfocus`; xdotool key Control_L; xdotool key Shift_L+Control_L+Alt_L+Right; xdotool windowactivate $FOCUSED"
    #cmd = "sleep .2; xdotool key Control_L; xdotool key Shift_L+Control_L+Alt_L+Right"
    cmd = "sleep .12; xte 'keydown Shift_L' 'keydown Control_L' 'keydown Alt_L' 'key Right' 'keyup Shift_L' 'keyup Control_L' 'keyup Alt_L' 'keyup Right'"
    #cmd = "xdotool key R"
    bashRun(cmd, ctlTerm=True)
    #debug("Running it right...", Level=2)
    #xdotool key Control_L+Alt_L+Right
  elif left:
    #cmd = "sleep .12; xdotool key Shift_L+Control_L+Alt_L+Left"
    cmd = "sleep .12; xte 'keydown Shift_L' 'keydown Control_L' 'keydown Alt_L' 'key Left' 'keyup Shift_L' 'keyup Control_L' 'keyup Alt_L' 'keyup Left'"
    #cmd = "xdotool key L"
    bashRun(cmd, ctlTerm=True)
    #debug("Running it Left...", Level=2)
    
  elif desktopInt != -1:
    #this needs to do something.... right? 
    pass
  #wait for switching
  time.sleep(.2)
  updateDisplay(interfaceOnly=True)
  """
  #add support for compiz and the like
  if numDesktops == 1:
    #I have to calculate num_desktops via wm's "_NET_WORKAREA" and "_NET_DESKTOP_GEOMETRY" values... lame
    numDesktops = int(ewmh.getDesktopGeometry()[0]/ewmh.getWorkArea()[2])
    useViewPort = True
    
  if activeDesktop == 0:
    activeDesktop = ewmh.getDesktopViewPort()[0]/ewmh.getWorkArea()[2]
    useViewPort = True
  
  
  if desktopInt == -1:
    if right:
      debug("YEP...", Level=2)
      if activeDesktop < numDesktops -1:
        desktopInt = activeDesktop + 1
      else:
        desktopInt = 0
        
    elif left:
      if activeDesktop <= 0:
        desktopInt = numDesktops - 1
      else:
        desktopInt = activeDesktop - 1
  
  desktopInt = int(desktopInt)
  movedBy = desktopInt - activeDesktop
  #desktopInt = 2
  #compiz and the like
  if useViewPort:
    
    displaySize = ewmh.getWorkArea()[2]
    
    thisWindow = ewmh.getActiveWindow()
    thisWindowGeometry = thisWindow.get_geometry().__dict__['_data']
    yOffset = thisWindowGeometry['y'] % displaySize
    
    #move janit and term.
    if movedBy < 0:
      X = thisWindowGeometry['x'] + int(displaySize * (numDesktops))
      debug(X)
    else:
      X = thisWindowGeometry['x'] + int(displaySize * movedBy)
      debug(X)
      
      
    ewmh.setMoveResizeWindow(thisWindow, x=X, y=thisWindowGeometry['y'], w=thisWindowGeometry['width'], h=thisWindowGeometry['height'])

    #switch destkop
    debug("INFO move to destkop: " + str(desktopInt), Level=2)
    ewmh.setDesktopViewport(displaySize*desktopInt,0)
  else:
    ewmh.setCurrentDesktop(desktopInt)
    
  debug("Before", Level=2)
  ewmh.display.flush()
  debug("after", Level=2)
  #ewmh.setMoveResizeWindow(thisWindow, x=thisWindowGeometry['x'], y=thisWindowGeometry['y'], w=thisWindowGeometry['width'], h=thisWindowGeometry['height'])
  #ewmh.display.flush()
  """
def setActiveWindow(name):
  if name.startswith("\\"):
    name = name[1:]
  activeDesktop = getDesktopString(justInt=True)
  for win in ewmh.getClientList():
    #check if this is our desktop
    if ewmh.getWmDesktop(win) == activeDesktop:
      #check if this is the window we want to set active
      if name == str(ewmh.getWmName(win))[2:-1]:
        ewmh.setActiveWindow(win)
          
  
  
def getWindows(filterByDestkop=True):
  windowNames = []
  activeDesktop = getDesktopString(justInt=True)
  for win in ewmh.getClientList():
    if filterByDestkop:
      if ewmh.getWmDesktop(win) == activeDesktop:
        windowNames.append(str(ewmh.getWmName(win))[2:-1])
  return windowNames
