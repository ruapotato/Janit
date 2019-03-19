#!/usr/bin/python3
#Janit GPL3
#Copyright (C) 2019 David Hamner

#This program is free software: you can redistribute it and/or modify
#it under the terms of the GNU General Public License as published by
#the Free Software Foundation, either version 3 of the License, or
#(at your option) any later version.

#This program is distributed in the hope that it will be useful,
#but WITHOUT ANY WARRANTY; without even the implied warranty of
#MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#GNU General Public License for more details.

#You should have received a copy of the GNU General Public License
#along with this program. If not, see <http://www.gnu.org/licenses/>.


import sys
import os

import Janit as janit
#setup path
mainDir = janit.os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, mainDir)


#print(dir(janit))

#run command in a thread
def runInThread(function, args):
  #janit.debug("RUNNING function: " + str(globals()[function]([])), Level=1)
  try:
    for bashOut in globals()[function](args):
      #check if this is a cmd for us...
      if bashOut == "...":
        janit.InputFocus = "bash"
        janit.forceWhileLoop =True
        continue
      #pipe bash commands to active bash session
      bashOut = bashOut + '\n'
      os.write(janit.masters[janit.outPutScreen], bashOut.encode())
      #debug("Piping: " + str(bashOut))
  except TypeError as e:
    janit.debug("done in thread:" + str(e), Level=2)
    return #no bash commands yielded
  except Exception as e:
    janit.debug("Error running: " + function + "(" + str(args) + ") " + str(repr(e)), Level=3)
    return
  janit.debug("done in thread ", Level=2)
  return



def main():

  janit.termSize = janit.vtSize()
  janit.oldTermSize = janit.termSize
  TryAutocomplete = False
  janit.MENU_CAN_RUN = ""
  #TODO update janit.maxInputSize on resize...
  janit.maxInputSize = janit.termSize[1] - 5
  janit.inputline = janit.termSize[0] - 1


  #setup outputSpace
  janit.outputStart = janit.termSize[0] - 4


  #setup init V-term
  janit.debug(str((janit.termSize[1], janit.termSize[0] - 2)))
  
  
  newScreen = janit.pyte.screens.HistoryScreen(janit.termSize[1],janit.termSize[0] - 2,history=1000,ratio=0.5)
  #newScreen.set_margins(janit.termSize[0] - 2, janit.termSize[1])
  #newScreen.set_margins(janit.termSize[0] - 2, janit.termSize[1]/2)
  #newScreen.alignment_display()
  #debug("80 : " + str(janit.termSize[1]))
  
  janit.screens.append(newScreen)
  janit.streams.append(janit.pyte.ByteStream(janit.screens[-1]))


  #setup colors n stuff
  emptyLine = ""
  for jojo in range(0, janit.termSize[1]):
    emptyLine = emptyLine + " "


  
  #setup input prompt
  #stdscr.move(janit.inputline, 0)
  #stdscr.addstr(promptTxt,janit.curses.color_pair(promptColor))
  #stdscr.refresh()



  #check for chroot/systemd-machine running bashServer.py with /tmp shared(connections are made via sockets)
  #OS_LIST = bashServerList()
  #newChroot = False

  #set input focus (bash or janit)
  janit.InputFocus = "janit"

  #mouse stuff
  mouseEvent = []
  clickTime = time.time()
  selectionMode = False

  #setup vars for main loop
  janit.commandText = ""
  displayText = ""
  
  commandSentence = ""

  
  janit.canComplete = []
  janit.inputOffset = 0
  level = 1
  janit.forceWhileLoop = True
  janit.c = "KEY_RESIZE"
  janit.rawC = ""
  firstRun = True


  #kick off shell thread (the middle bash part)
  janit.bashThreads = []

  #for ubuntu use
  #janit.bashThreads.append(janit.threading.Thread(target=janit.bashScreenRef, kwargs={"nativeBash": False, "OS": 'ubuntu'}))
  #for native OS
  janit.bashThreads.append(janit.threading.Thread(target=janit.bashScreenRef))
  janit.bashThreads[-1].start()
  
  janit.debug("INIT: " +janit.initCMD)
  #test the bash shit..
  janit.bashRun(janit.initCMD)

  #wait for tty to be ready and run cmd
  
  time.sleep(.02)

  #done setting shit up. This is the main loop
  while janit.RUNNING:
    try:
      janit.debug('tick')

      # get keyboard input, returns -1 if none available (janit.forceWhileLoop set to true will let you set janit.c manually)
      if not janit.forceWhileLoop:
        try:
          if not janit.TTYReady:
            janit.TTYReady = True
            #run a good update
            janit.updateDisplay(rerender=True)
          #c = janit.stdscr.getkey()
          #c = sys.stdin.read(1)
          janit.rawC = sys.stdin.buffer.peek()
          janit.c = sys.stdin.read(1)
        except Exception:
          janit.debug("Error reading from term")
          #try again
          continue
      else:
        janit.forceWhileLoop = False
        janit.rawC = ""
      
      TryAutocomplete = False #only set to try when tab is pressed

      ####################remap keys... ################
      #Mostly cuz I had to move away from janit.curses (Cannot get keys on a diff thread than the one that draws)
      
      
      if len(janit.c) < len(janit.rawC) and not firstRun:
        #clear read buffer
        sys.stdin.read(len(janit.rawC) - len(janit.c))

        #look for shit
        #          Ctrl + Right
        if janit.rawC == b'\x1b[1;5C':
          janit.c = "kRIT5"

        #            Ctrl + Left
        elif janit.rawC == b'\x1b[1;5D':
          janit.c = "kLFT5"

        #            Ctrl + up
        elif janit.rawC == b'\x1b[1;5A':
          janit.c = "kUP5"

        #            Ctrl + Down
        elif janit.rawC == b'\x1b[1;5B':
          janit.c = "kDN5"

        #            right
        elif janit.rawC == b'\x1b[C':
          janit.c = "KEY_RIGHT"

        #            left
        elif janit.rawC == b'\x1b[D':
          janit.c = "KEY_LEFT"

        #            up
        elif janit.rawC == b'\x1b[A':
          janit.c = "KEY_UP"

        #            down
        elif janit.rawC == b'\x1b[B':
          janit.c = "KEY_DOWN"

        #            Delete
        elif janit.rawC == b'\x1b[3~':
          janit.c = "KEY_DC"

        #            Shift + Tab
        elif janit.rawC == b'\x1b[Z':
          janit.c = "KEY_BTAB"

        #            Alt + .
        elif janit.rawC == b'\x1b.':
          janit.c = "altDot"

        #            Ctrl + Left
        elif janit.rawC == b'\x1b[1;5D':
          janit.c = "kLFT5"

        #            Ctrl + Left
        elif janit.rawC == b'\x1b[1;5D':
          janit.c = "kLFT5"
        elif janit.rawC.startswith(b'\x1b[<0;'):
          strsplit = str(janit.rawC).split(';')
          x = strsplit[-2]
          y = strsplit[-1]
          janit.click(x=x, y=y)
          janit.c = ""
          janit.rawC = ""
        elif janit.rawC.startswith(b'\x1b[<2'):
          strsplit = str(janit.rawC).split(';')
          x = strsplit[-2]
          y = strsplit[-1]
          janit.click(x=x, y=y, right=True)
          janit.c = ""
          janit.rawC = ""
        #History page up/down
        elif janit.rawC.startswith(b'\x1b[5~'):
          janit.screens[janit.outPutScreen].prev_page()
          #janit.debug(str(janit.screens[janit.outPutScreen].history.position), Level=2)
          janit.c = ""
          janit.rawC = ""
          janit.updateDisplay(rerender = True)
        elif janit.rawC.startswith(b'\x1b[6~'):
          janit.screens[janit.outPutScreen].next_page()
          #janit.debug(str(janit.screens[janit.outPutScreen].history.position), Level=2)
          janit.c = ""
          janit.rawC = ""
          janit.updateDisplay(rerender = True)
        else:
          janit.debug("Unhandled KEY: "+ str(janit.rawC), Level=2) #TODO don't let this happen

          #janit.debug(str(janit.pyte.screens.HistoryScreen(80,44,history=100,ratio=0.5).display), Level=2)


          #janit.screens[janit.outPutScreen].position = 0
          #janit.screens[janit.outPutScreen].index = 0
          #janit.debug(str(janit.screens[janit.outPutScreen].), Level=2)
      else:
        #the only esc key that is one char long is... esc... :)
        if janit.c == "\x1b":
          janit.c = "KEY_ESC"


      #mouse input (TODO, needs redone)
      """
      if '\x1b[<' == c:
        janit.c = ""
        janit.debug("Mouse Event")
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
            #janit.curses.mousemask(janit.curses.ALL_MOUSE_EVENTS)
            janit.debug("MouseMode set to select")
            janit.curses.mousemask(0)
            selectionMode = True
          else:
            janit.debug("not a double click... too slow")
        else:
          janit.debug(str(oldData) + " != " + str(mouseEvent), Level=2)
        janit.debug("EventInfo: " + str(mouseEvent), Level=2)
        clickTime = time.time()
      else:
        mouseEvent = []
      """



      ############################################################################################################
      #####KEYs are setup, janit.rawC is input data, janit.c is a char or a readable name like KEY_FISH###########
      ############################################################################################################
      #Resize!
      if janit.c == 'KEY_RESIZE' or janit.doResize:
        #print("Resizing TTYs")
        janit.TTYReady = False
        janit.termSize = janit.vtSize()
        janit.debug("Resizing to: " + str(janit.termSize), Level=2)
        janit.maxInputSize = janit.termSize[1] - 5
        janit.inputline = janit.termSize[0] - 1
        janit.outputStart = janit.termSize[0] - 4
        #loop all screen and resize:
        for screenData in janit.renderWhere:
          if len(janit.screens) - 1 < screenData[0]:
            #TTY is not setup
            janit.debug("SKIPPING ", Level=2)
            continue
          janit.debug("Data: " + str(screenData), Level=2)
          janit.screens[screenData[0]].resize(screenData[3], screenData[4])
          janit.screens[screenData[0]].set_margins(screenData[3], screenData[4])
          winSize = janit.struct.pack("HHHH", screenData[3], screenData[4], 0, 0)
          janit.fcntl.ioctl(janit.masters[screenData[0]], janit.termios.TIOCSWINSZ, winSize)
          janit.commandText = ""

        """
        for screenIndex in range(0, len(janit.screens)):
          janit.screens[screenIndex].resize(janit.termSize[0] - 2, janit.termSize[1])
          janit.screens[screenIndex].set_margins(janit.termSize[0] - 2, janit.termSize[1])
          #build resize string
        """
        #resize ttys
        #vt100String = str.encode("\x1b[8;" + str(janit.termSize[0] - 2) + ";" + str(janit.termSize[1]) + "t") #Might not be needed
        #write resize to terms
        #tput cols; tput lines
        #I don't know if this helps at all....
        #for activeStream in janit.streams:
          #activeStream.feed(vt100String)

        #send base resize CMD(bypassing the vt100String)
        #for stdInThing in janit.masters:
          #winSize = janit.struct.pack("HHHH", janit.termSize[0] - 2, janit.termSize[1], 0, 0)
          #janit.fcntl.ioctl(stdInThing, janit.termios.TIOCSWINSZ, winSize)

        #check if resize has stopped
        try:
          pass
          #stdscr.move(janit.inputline, 0)
        except Exception:
          #term resized too fast, try again
          janit.forceWhileLoop = True
          continue
        
        
        janit.InputFocus = "janit"
        janit.forceWhileLoop = True
        janit.c = ""
        janit.doResize = False
        continue
      #setup outputSpace


      #change Desktops
      if janit.WM and janit.InputFocus == 'janit':
        if janit.c == 'KEY_LEFT':
          janit.setDesktop(left=True)
        elif janit.c == 'KEY_RIGHT':
          janit.setDesktop(right=True)
      #TODO handle key_up in menu
      #done processing arrows
      if janit.InputFocus == "janit" and (janit.c == "KEY_LEFT" or janit.c == "KEY_RIGHT" or janit.c == "KEY_UP" or janit.c == "KEY_DOWN"):
        janit.c = ""



      #change input focus
      janit.debug("INFO: RUN WITH c='" + janit.c + "'")
      if janit.c == 'kDN5':
        janit.InputFocus = "janit"
        #force janit to update
        janit.forceWhileLoop = True
        janit.c = ""
        continue
      elif janit.c == 'kUP5':
        janit.InputFocus = "bash"
        janit.menuShowing = False
        #force bash up refresh
        janit.os.write(janit.masters[janit.outPutScreen], " \b".encode())
        continue
      if janit.c == "KEY_BTAB":
        janit.c = ""
        if janit.keyLayout == "Windows":
          #toggle janit.InputFocus
          if janit.InputFocus == "bash":
            janit.InputFocus = "janit"
          else:
            janit.InputFocus = "bash"
            janit.menuShowing = False
            janit.os.write(janit.masters[janit.outPutScreen], " \b".encode())
          
          janit.forceWhileLoop = True
          continue

      #kRIT5 = ctrl + right
      #switch input janit.screens
      switched = False
      if janit.c == 'kRIT5' or (janit.c == "KEY_RIGHT" and janit.keyLayout == "Windows" and janit.InputFocus == "janit") or firstRun:
        firstRun = False
        janit.c = ""
        janit.TTYReady = False
        janit.outPutScreen = janit.outPutScreen + 1
        switched = True

        #TODO rename outPutScreen to inPutScreen
        renderNotFound = True
        for rendered in janit.renderWhere:
          if rendered[0] == janit.outPutScreen:
            renderNotFound = False
        #New screen not being displayed
        if renderNotFound:
          janit.renderWhere[0][0] = janit.outPutScreen
      
      if janit.c == 'kLFT5' or (janit.c == "KEY_LEFT" and janit.keyLayout == "Windows" and janit.InputFocus == "janit"):
        janit.c = ""
        janit.TTYReady = False
        if janit.outPutScreen > 0:
          janit.outPutScreen = janit.outPutScreen - 1
          switched = True
          renderNotFound = True
          for rendered in janit.renderWhere:
            if rendered[0] == janit.outPutScreen:
              renderNotFound = False
          #New screen not being displayed
          if renderNotFound:
            janit.renderWhere[0][0] = janit.outPutScreen
   
      
      if len(janit.outputData) <= janit.outPutScreen:
        janit.openTTY()
      """
      #handle chroot
      if newChroot:
        #add new screen to end of janit.screens (this will init a new bash session)
        janit.outPutScreen = len(janit.outputData)
      
      
      
      #init new bash session
      if len(janit.outputData) <= janit.outPutScreen:
        janit.termSize = janit.stdscr.getmaxyx()
        janit.debug("NEW bash session")
        janit.outputData.append([])
        janit.renderedData.append([])
        #kick off shell thread (the middle bash part)
        masterNew, slaveNew = pty.openpty()
        janit.masters.append(masterNew)
        janit.slaves.append(slaveNew)
        #open new virt term
        newScreen = janit.pyte.Screen(janit.termSize[1], janit.termSize[0] - 2)
        #debug("80 : " + str(janit.termSize[1]))
        janit.screens.append(newScreen)
        janit.streams.append(janit.pyte.ByteStream(janit.screens[-1]))
      
        #wait for tty to be ready
        time.sleep(.02)
        #try to a connect over socket
        if newChroot:
          janit.bashThreads.append(janit.threading.Thread(target=janit.bashScreenRef, kwargs={"nativeBash": False, "OS": chrootOS}))
          #done adding new chroot
          newChroot = False
        #just open host bash
        else:
          janit.bashThreads.append(janit.threading.Thread(target=janit.bashScreenRef))
        janit.bashThreads[-1].start()
      
        janit.bashRun(initCMD)
        janit.c = 'KEY_RESIZE' #force resize
        janit.forceWhileLoop = True
        continue
        """
      
      if switched:
        #force update
        janit.os.write(janit.masters[janit.outPutScreen], " \b".encode())
        #janit.updateDisplay(rerender = True)
        #c = 'KEY_RESIZE' #force resize
        janit.c = ""
        janit.forceWhileLoop = True
        continue
      
      janit.debug("screen: " + str(janit.outPutScreen))

      #capture mouse input if we entered anything normal
      if selectionMode and len(janit.c) == 1:
        janit.curses.mousemask(janit.curses.ALL_MOUSE_EVENTS)
        janit.debug("Set mouseMode to click interface")

      #handle mouseEvent
      if janit.c == "" and mouseEvent != []:
        pass#TODO
        #CLICK_MAP = [[(1,2),(1,4), 'toggleMenu']]
        #check if click is in range
        #read tag and do something.

      
      ###################################################################
      ##############bash mode.. pipe shit to bash########################
      ###################################################################
      if janit.InputFocus == "bash":

        #esc blocks next key input BUG
        #if janit.rawC == "\x1b":
        if janit.c == "CTRL_C":
          janit.rawC = b'\003'
        if janit.c == "CTRL_Z":
          janit.rawC = b'\003'
        
        if type(janit.rawC) == bytes:
          #janit.debug("Bytes to bash", Level=2)
          janit.os.write(janit.masters[janit.outPutScreen], janit.rawC)
        elif type(janit.rawC) == str:
          janit.os.write(janit.masters[janit.outPutScreen], janit.rawC.encode())
        else:
          janit.debug("Cannot write to bash screen: " + str(type(janit.rawC)), Level=2)

      ########################################################################
      ############################time for janit##############################
      ########################################################################
      if janit.InputFocus == "janit" or janit.forceWhileLoop:

        #Catch/handle ctrl + ]
        c_clean = str(janit.c.encode("utf8"))[2:-1]
        if c_clean == "\\x1d":
          #debug(c.encode("utf8"), Level=2)
          continue


        ##########################run command!! :) #############################
        if janit.c == '\n':
          janit.menuShowing = False
          #add new line to ouput if no text was entered
          if janit.commandText.strip() == "":
            janit.InputFocus = "bash"
            if janit.keyLayout == "Linux":
              janit.os.write(janit.slaves[janit.outPutScreen], "\nCtrl + ↓\n to swich back to menu".encode())
              janit.os.write(janit.masters[janit.outPutScreen], "\n".encode())
            elif janit.keyLayout == "Windows":
              janit.os.write(janit.slaves[janit.outPutScreen], "\nShift + Tab\n to swich back to menu".encode())
              janit.os.write(janit.masters[janit.outPutScreen], "\n".encode())
            continue
          
          janit.lowerCMD = janit.commandText.split(" ")[0].lower()
          janit.enteredCMD = janit.commandText.split(" ")[0]
          #check if we need to change the string case
          if (janit.lowerCMD in janit.lowerImportedCMD) and not (janit.enteredCMD in janit.importedCMD):
            for cmd in janit.importedCMD:
              if janit.lowerCMD == cmd.lower():
                janit.enteredCMD = cmd
                break
          janit.debug("CMD: " + janit.enteredCMD, Level=1)
          if janit.enteredCMD in janit.importedCMD:
            importedDef = janit.enteredCMD
            argz = janit.commandText.split(" ")[1:]
            janit.debug("cmdDef: " + importedDef)
            janit.debug("argz: " +str(argz))
            janit.threading.Thread(target=runInThread, args=(importedDef,argz,)).start()
            janit.debug("Started CMD: " + janit.enteredCMD, Level=2)
            janit.forceWhileLoop = True
            janit.updateDisplay(rerender = True, interfaceOnly=True)
            janit.c = ""
           
          #handle display command
          #EX: 1 2/3
          test = janit.commandText.replace(' ','').replace('/','')
          if test.isdigit():
            #check we have all needed TTYs open
            test2 = janit.commandText.replace(' ','~').replace('/','~')
            #don't start with a split or end with one
            test2 = test2.strip("~")
            test2 = test2.split('~')
            
            canRun = True
            for ttyName in test2:
              ttyName = int(ttyName)
              if ttyName + 1 > len(janit.slaves):
                janit.debug("Display: '" + str(ttyName) + "' is not open", Level=3)
                janit.commandText = ""
                canRun = False
            if canRun:
              janit.split(janit.commandText.strip(' /'))
              #janit.debug("FIshfi", Level=2)
              janit.doResize = True
              janit.forceWhileLoop = True
            continue
          #This cannot be in this file! TODO: Move to ssh.py
          #check if this is an ssh command
          if janit.commandText in janit.tabSSH():
            janit.threading.Thread(target=runInThread, args=("ssh",janit.commandText,)).start()
            #ssh(janit.commandText)

          #check if we should exit
          if janit.commandText == "exit":
            #this will let the threads kill themselfs.
            janit.RUNNING = False
            for bash in janit.masters:
              janit.os.write(bash, "exit\n".encode())
          
          
          if janit.commandText.startswith("\\"):
            #setup lowercase list
            lowerWindows = [x.lower() for x in janit.openWindows]
            #if janit.commandText.lower() in lowerWindows: #janit.openWindows is updated in displayCore.py
              #debug("TRY windowActive Oh...", Level=2)
              #janit.setActiveWindow(janit.commandText)
            #else:
            for windowIndexer in range (0, len(janit.openWindows)):
              #setup lower name to compare
              winName = lowerWindows[windowIndexer][1:]
              if winName in janit.commandText.lower():
                janit.debug("TRY windowActive", Level=2)
                #Used mixed case (upper and lower) to switch window
                janit.setActiveWindow(janit.openWindows[windowIndexer][1:])
            #for winName in lowerWindows:
              #winName = winName[1:]
              #if winName in janit.commandText:
                #janit.setActiveWindow(winName)

          #if we enter done... reset target shit
          if janit.commandText == 'done':
            janit.objectOfAttention = []
            janit.menuFilter = janit.menuFilter = ["Applications", ""]
            janit.updateDisplay(rerender = True, interfaceOnly=True)
          
          if janit.commandText == 'next' or janit.commandText == 'previous' or janit.commandText == 'back':

            #find current target
            currentFile = ""
            for obj in janit.objectOfAttention:
              if obj[0] == "FILE":
                currentFile = obj[1]
            
            
            if currentFile != "":
              #get new file
              if janit.commandText == 'previous' or janit.commandText == 'back':
                newFile = findAlike(currentFile, direction='back')
              else:
                newFile = findAlike(currentFile)
              janit.debug(newFile)

            #update target
            for obj in janit.objectOfAttention:
              if obj[1] == currentFile:
                obj[1] = newFile

            #reset stuff and fouce update
            janit.commandText = ""
            #janit.updateDisplay(interfaceOnly=True, rerender = True)
            janit.c = ""
            janit.forceWhileLoop = True
            continue
          
          
          if janit.MENU_CAN_RUN:
            #parse options
            #Hack support for %U and %u (treat like %f)
            janit.MENU_CAN_RUN = janit.MENU_CAN_RUN.replace('%U', '%f')
            janit.MENU_CAN_RUN = janit.MENU_CAN_RUN.replace('%u', '%f')
            janit.MENU_CAN_RUN = janit.MENU_CAN_RUN.replace('%F', '%f')

            #%f (single file)
            if '%f' in janit.MENU_CAN_RUN:
              for attention in janit.objectOfAttention:
                if attention[0] == "FILE":
                  janit.MENU_CAN_RUN = janit.MENU_CAN_RUN.replace("%f", "'" + attention[1] + "'")
            
            janit.debug("running Menu cmd " + janit.MENU_CAN_RUN)
            #cut off unhandled % things
            janit.MENU_CAN_RUN = janit.MENU_CAN_RUN.split("%")[0]
            #print("# " + janit.MENU_CAN_RUN)
            janit.bashRun(janit.MENU_CAN_RUN + ' &')
          else:
            janit.understand(janit.commandText)
            janit.debug("command: " + janit.commandText.replace("\n", ""))
          janit.commandText = ""
          janit.c = ""


        #catch tab (for janit.autocompleteInfo)
        if janit.c == "\t":
          if janit.commandText == "":
            #janit.updateDisplay(toggleMenu=True, interfaceOnly=True, rerender = True)
            janit.menuShowing = not janit.menuShowing
            janit.debug('menu toggled')
          else:
            TryAutocomplete = True
          janit.c = ''
        #handle backspace
        if janit.c == "\x7f":
          #debug("BACKSPACE>>>>>>>>>>>")
          deletedKey = ""
          #don't delete the prompt :)
          if janit.commandText == "":
            continue
          if janit.inputOffset == 0:
            deletedKey = janit.commandText[-1]
            janit.commandText = janit.commandText[:-1]
          else:
            deletedKey = janit.commandText[janit.inputOffset -1]
            janit.commandText = janit.commandText[:janit.inputOffset-1] + janit.commandText[janit.inputOffset:]

          #update dispaly on multi line input
          if deletedKey == "\n":
            #we need to update the middle text as well..
            janit.updateDisplay(interfaceOnly=False)
          #reset janit.c so we don't add it to the command
          janit.c = ""

        #handle left
        if janit.c == "KEY_LEFT":
          #don't let you left key off the screen :)
          if abs(janit.inputOffset) < len(janit.commandText) and janit.inputOffset <= 0:
            janit.inputOffset = janit.inputOffset - 1
          janit.c = ""

        #handle key right
        if janit.c == "KEY_RIGHT":
          #only alow moving right if we have already moved left :)
          if janit.inputOffset < 0:
            janit.inputOffset = janit.inputOffset + 1
          janit.c = ""
        
        if janit.c == "KEY_ESC":
          janit.c = ""
          janit.objectOfAttention = []
          janit.menuFilter = janit.menuFilter = ["Applications", ""]
        #find index to write this to the screen:
        janit.promptIndex = len(janit.promptTxt)


        #check if char in not a single char
        #if len(janit.c) > 1:
          #debug("Warning: Unhandled janit.curses string: '" + janit.c + "'")
          #c = ""

        #add char to janit.commandText
        if janit.inputOffset == 0:
          janit.commandText = janit.commandText + janit.c
        else:
          if janit.c != "":
            janit.commandText = janit.commandText[:janit.inputOffset] + janit.c + janit.commandText[janit.inputOffset:]


        #rename ~ to real path
        if janit.commandText == "~":
          janit.commandText = janit.os.path.expanduser("~") + "/"
        if janit.commandText == "./":
          janit.commandText = janit.os.getcwd() + "/"




        #command text is half setup...

        #find what to janit.autocomplete
        janit.autocomplete = []

        #if no target yet
        if len(janit.objectOfAttention) == 0:
          if janit.commandText.startswith("/") or janit.commandText.startswith("./") or janit.commandText.startswith("~"):
            #lets janit.autocomplete a file Yo
            janit.autocomplete = janit.findFiles(janit.commandText)
        #find autocompleGrids #TODO this looks old and unused...

        #find janit.autocomplete options
        #reset stuff
        janit.canComplete = []


        #if we are finding a window
        completeOnlyPartPath = False
        possibleWindows = []
        searchName = janit.commandText[1:].lower()
        if janit.commandText.startswith("\\"):
          #setup lowercase list
          lowerWindows = [x.lower() for x in janit.openWindows]
          if janit.commandText.endswith(":"):
            #janit.commandText = janit.commandText[:-1]
            completeOnlyPartPath = True
            searchName = searchName[:-1]
          for win in lowerWindows:
            if searchName in win:
              if  win.startswith("\\" + searchName):
                if not completeOnlyPartPath:
                  possibleWindows.append(janit.commandText + win[len(janit.commandText):])
              else:
                possibleWindows.append(janit.commandText + ":" + win[1:])


        #find word we are entering atm
        #for files just autocomp all of janit.commandText
        if janit.commandText.startswith("/"):
          lastWord = janit.commandText
        #for other commands... strip off categories and autocomp what is left.
        else:
          lastWord = janit.commandText
          for cat in janit.mainMenuCategoriesNameArr:
            if lastWord.startswith(cat):
              lastWord = lastWord[len(cat)+1:]
              break
        
        janit.debug("lastWord: " + lastWord)

        #call external janit.autocomplete
        tmpCMD = janit.commandText.split(" ")[0].strip()
        tmpArgs = " ".join(janit.commandText.split(" ")[1:])
        #debug(str(tmpArgs), Level=2)
        if len(janit.commandText.split(" ")) > 1 and tmpCMD.lower() in janit.lowerImportedCMD:
          #check if we have a tab function
          mightHave = "tab_" + tmpCMD.lower()
          if mightHave in janit.importedCMD:

            ###Add try
            try:
              #janit.debug(str("tab_test" in str(globals())), Level=3)
              tabData = ""
              tabData = globals()[mightHave](tmpArgs)
            except Exception as e:
              janit.debug("Error running : " + str(globals().keys()) + "(" + str(tmpArgs) + ") " + str(repr(e)), Level=3)
              raise(e)
              tabData = ""
            #debug(str(tabData), Level=3)
            #debug("README: " + str(tabData), Level=2)
            if isinstance(tabData, str):
              janit.autocomplete = janit.autocomplete + [tabData]
            elif isinstance(tabData, list):
              janit.autocomplete = janit.autocomplete + tabData


        ####################################################################
        ####################Setup what we can autoComp######################
        ####################################################################
        janit.autocomplete = janit.autocomplete + janit.menuAutoComp

        #add categories/Desktop Entrys to auto complete
        janit.autocomplete = janit.autocomplete + janit.mainMenuCatList
        janit.autocomplete = janit.autocomplete + list(janit.desktopApplications.keys())

        #add janit.importedCMD to auto complete
        janit.autocomplete = janit.autocomplete + janit.importedCMD

        #add open windows
        janit.autocomplete = janit.autocomplete + possibleWindows #janit.openWindows

        #add SSH
        janit.autocomplete = janit.autocomplete + janit.tabSSH()

        #don't care about case
        allLower = [x.lower() for x in janit.autocomplete]
        #loop what we can janit.autocomplete and filter by janit.commandText (janit.autocomplete -> janit.canComplete)
        janit.canComplete = []
        for possibilityIndex in range(0, len(allLower)):
          if allLower[possibilityIndex].startswith(lastWord.lower()) and lastWord != "":
            thisThing = [janit.promptIndex + len(janit.commandText) - len(lastWord), janit.autocomplete[possibilityIndex]]
            if thisThing not in janit.canComplete:
              janit.canComplete.append(thisThing)
          ####needs cleaned
          if commandSentence != "":
            if allLower[possibilityIndex].startswith(lastWord.lower()):
              janit.canComplete.append([janit.promptIndex + len(janit.commandText) - len(lastWord), janit.autocomplete[possibilityIndex]])
            else:
              janit.canComplete.append([janit.promptIndex + len(janit.commandText + " "), janit.autocomplete[possibilityIndex]])
        #debug("janit.canComplete " +  str(janit.canComplete),Level=3)



        ##READ janit.canComplete and append to command Text
        #try a part autoComplete
        #debug("TheBug: " + str(TryAutocomplete) + " " + str(len(janit.canComplete)) ,Level=3)
        janit.commandTextLower = janit.commandText.lower()

        #setup tryComplete with chars in common
        tryComplete = []
        if TryAutocomplete and len(janit.canComplete) >= 1:
          needsAdded = ""
          #if we have more than one, find common chars
          if len(janit.canComplete) > 1:
            common = ""
            testText = janit.canComplete[0][1]
            foundDifference = False
            for tmpIndex in range(0, len(testText)):
              #debug("index: "+ str(tmpIndex), Level=3)
              for testItem in janit.canComplete:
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
              #overwite janit.canComplete with common text
              tryComplete = [[janit.canComplete[0][0], common]]
              #debug("less Fuck",Level=3)
          else:
            tryComplete = janit.canComplete

          
          if tryComplete != []:
            for char in tryComplete[0][1].split(janit.commandTextLower)[-1]:
              testingFor = needsAdded.lower() + char.lower()
              for completeOption in tryComplete:
                thisOptionsText = completeOption[1]
                #thisOptionsText = thisOptionsText.split(janit.commandText)[-1]
                thisOptionsText = thisOptionsText[len(janit.commandText):]
                #debug("if: " + thisOptionsText + " startswith " + testingFor, Level=2)
                if thisOptionsText.lower().startswith(testingFor):
                  needsAdded = needsAdded + char
                  #debug("needsAdded: " + needsAdded, Level=2)
                else:
                  break

            #we have needsAdded setup now...
            if needsAdded != "":
              if janit.inputOffset == 0:
                if janit.commandText == lastWord:
                  janit.commandText = janit.commandText + needsAdded
                else:
                  janit.commandText = janit.commandText[:len(lastWord)*-1] + needsAdded
              else:
                if janit.c != "":
                  #TODO having an janit.inputOffset will not work for tab-complete
                  janit.commandText = janit.commandText[:janit.inputOffset] + needsAdded + janit.commandText[janit.inputOffset:]
              janit.debug("GOOD STUFF: " + needsAdded)



        #janit.commandText is setup and tabbed...


        #update menu display
        #check if we have a valid categorie in buffer
        knownCat = ""
        foundCommands = ""
        janit.desktopApplications
        janit.applicationCategories


        #check for a valid command
        #strip off categories
        tmpText = janit.commandText
        for cat in janit.mainMenuCategoriesNameArr:
          if tmpText.startswith(cat):
            tmpText = tmpText[len(cat)+1:]
            break
        tmpText = tmpText.strip()
        #tmpText has the categorie removed
        for appName in list(janit.desktopApplications.keys()):
          if tmpText.lower() == appName.lower():
            foundCommands = appName


        #reset janit.MENU_CAN_RUN if it was set before
        if not foundCommands and janit.MENU_CAN_RUN:
          janit.MENU_CAN_RUN = ""


        #show menu filtered by a categorie
        lowerCatList = [x.lower() for x in janit.mainMenuCatList]
        if janit.commandText.split(" ")[0].strip().lower() in lowerCatList and not foundCommands:
          janit.debug("Found menu categorie")
          textToShow = janit.commandText.split(" ")[0].strip().lower()
          textToShow = textToShow[0].upper() + textToShow[1:]
          janit.menuFilter = ["Applications", textToShow]
          janit.menuShowing = True
          janit.updateDisplay(interfaceOnly=True, rerender = True)
        #show menu for found command
        elif foundCommands:
          janit.menuFilter = ["Applications", foundCommands]
          janit.menuShowing = True
          janit.MENU_CAN_RUN = janit.desktopApplications[foundCommands]['Exec']
          janit.debug("Found menu Command: " + janit.MENU_CAN_RUN)
          janit.updateDisplay(interfaceOnly=True, rerender = True)
        #show apps menu
        elif janit.menuShowing and janit.menuFilter[0] == 'Applications':
          janit.menuFilter = ["Applications", ""]
          janit.updateDisplay(interfaceOnly=True, rerender = True)
        #hell if I know
        elif janit.menuShowing and janit.menuFilter[0] == 'Type':
          janit.updateDisplay(interfaceOnly=True, rerender = True)
        
        
        janit.updateDisplay()
        #stdscr.refresh()
    #hanle ctrl+c
    except (KeyboardInterrupt, Exception) as E:
      if isinstance(E, KeyboardInterrupt):
        janit.debug("ctrlc")
        janit.c = 'CTRL_C'
        janit.forceWhileLoop = True
      else:
        janit.debug("Main Loop Error: " + str(E), Level=3)
        raise(E)
      

  #MAIN LOOP OVER
  #cleanly exit
  for bash in janit.masters:
    #TODO, encode <ctrl-a>#<end>\nexit
    #for better bash exit
    janit.os.write(bash, "exit\n".encode())




#setup mouse events TESTING remove 'False'
if janit.WM and False: #mouse input is not done
  janit.curses.mousemask(janit.curses.ALL_MOUSE_EVENTS)



#########################################
#import CMDs#############################
#########################################
sys.path.insert(0, mainDir + "/Janit/cmd/")
janit.initModules = []
for fileWithCMDs in janit.os.listdir(mainDir + "/Janit/cmd/"):

  #filter stuff
  if "__" in fileWithCMDs:
    continue
  #lol... builds somthing like:  ['rename', 'tell'] by reading ./plugins/*
  janit.initModules.append(fileWithCMDs.split('.py')[0])

#TODO don't import files that use used names
for mod in janit.initModules:
  #don't import ewmhCORE if we don't need it
  #if not WM and mod == "ewmhCORE":
  modFile = mainDir + "/Janit/cmd/" + mod + ".py"
  #print(modFile)
  script = ""
  for pythonLine in open(modFile).readlines(): 
    script = script + pythonLine
    #don't add CORE file defs to auto complete
    if pythonLine.strip().startswith('def'):
      defName = pythonLine.split('def')[-1].split('(')[0].strip()
      if defName.startswith("_"):
        continue
      janit.importedCMD.append(defName)
      #debug not loaded yet
      #janit.debug('imported: ' + str(janit.importedCMD), Level=1)
  #print("running: " + script)
  try:
    exec(script)
  except Exception as e:
    raise(e)

janit.lowerImportedCMD = [x.lower() for x in janit.importedCMD]




#startup janit
janit.loadUserConfig()
janit.loadDesktopEntrys()
janit.initCon()

#try to exit clean
try:
  main()
except BaseException as e:
  print(repr(e))
  janit.time.sleep(0.1)
  raise(e)
  #janit.curses.endwin()


janit.time.sleep(0.1)
#janit.curses.endwin()
sys.exit()
