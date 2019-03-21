####################Starting with the most important##############################\
#broken :'( TODO 
def freethefish(args):
  #TODO have fish exit screen clean, wait and re-enter.
  #TODO start fish in randint place
  termSize = janit.vtSize()
  fishyx = [int(termSize[0]/2),0]
  oldFishyx = fishyx
  fishText = "><>"
  orgText = ""
  janit.fishRest = False

  
  while janit.RUNNING and not janit.fishRest:
    #janit.debug("Fish status: " + str(janit.fishRest), Level=3)    
    if orgText != "":
      for i in range(0, len(orgText)):
        try:
          janit.outputData[janit.outPutScreen][fishyx[0]][fishyx[1] + i].data = orgText[i]
        except Exception:
          pass
      #debug("Moving to: " + str(oldFishyx))
      #debug("added: " + str(orgText))

    #orgText = janit.stdscr.instr(fishyx[0], fishyx[1], 3)
    for i in range(0,3):
      try:
        orgText = orgText + janit.outputData[janit.outPutScreen][fishyx[0]][fishyx[1] + i].data
      except Exception:
        pass
    
    #outputData[janit.outPutScreen][fishyx[0]][fishyx[1]].data
    
    #janit.debug(orgText)
    #janit.debug(fishyx)
    
    
    for i in range(0, len(fishText)):
      try:
        janit.outputData[janit.outPutScreen][fishyx[0]][fishyx[1] + i].data = fishText[i]
      except Exception:
        pass
    #janit.stdscr.move(fishyx[0], fishyx[1])
    #janit.stdscr.addstr(fishText)
    janit.debug("HELLO", Level=3)
    oldFishyx = [fishyx[0], fishyx[1]] #Why The Fuck can't I put: oldFishyx = fishyx ???
    ###move fish
    direction = janit.random.randint(1,3)
    if direction == 2 and fishyx[0] < termSize[0] -5:
      fishyx[0] = fishyx[0] + 1 
    if direction == 3 and fishyx[0] > 2:
      fishyx[0] = fishyx[0] - 1
    #move forward
    if fishyx[1] < termSize[1] - 2:
      fishyx[1] = fishyx[1] + 1
    #fish at end of screen.. sleep and reset.
    else:
      #time.sleep(2)
      fishyx = [int(termSize[0]/2),0]
    #update screen
    #debug(yx)
    #sleep
    janit.time.sleep(.5)


def stopthefish(args):
    janit.debug("Fish status change: " + str(janit.fishRest), Level=3)
    janit.fishRest = True

def starwars(args):
  return(["telnet towel.blinkenlights.nl"])
