####################Starting with the most important##############################
def freethefish(args):
  #TODO have fish exit screen clean, wait and re-enter.
  #TODO start fish in randint place
  termSize = janit.stdscr.getmaxyx()
  fishyx = [int(termSize[0]/2),0]
  oldFishyx = fishyx
  fishText = "><>"
  orgText = ""
  janit.fishRest = False
  
  while janit.RUNNING and not janit.fishRest:
    #janit.debug("Fish status: " + str(janit.fishRest), Level=3)
    yx = janit.stdscr.getyx()
    
    if orgText != "":
      
      #debug("Moving to: " + str(oldFishyx))
      janit.stdscr.move(oldFishyx[0], oldFishyx[1])
      janit.stdscr.addstr(orgText)
      #debug("added: " + str(orgText))

    orgText = janit.stdscr.instr(fishyx[0], fishyx[1], 3)
    #janit.debug(orgText)
    #janit.debug(fishyx)
    
          
    janit.stdscr.move(fishyx[0], fishyx[1])
    janit.stdscr.addstr(fishText)
    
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
    janit.stdscr.move(yx[0], yx[1])
    janit.stdscr.refresh()
    #sleep
    janit.time.sleep(.5)


def stopthefish(args):
    janit.debug("Fish status change: " + str(janit.fishRest), Level=3)
    janit.fishRest = True

def starwars(args):
  return(["telnet towel.blinkenlights.nl"])
