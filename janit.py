#!/usr/bin/python3
#Janit GPL3
#Copyright (C) 2018 David Hamner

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

#setup path
mainDir = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, mainDir)

import Janit as janit
print(dir(janit))

#try to exit clean
try:
  janit.main()
except BaseException as e:
  print(repr(e))
  janit.time.sleep(0.1)
  janit.curses.endwin()


janit.time.sleep(0.1)
janit.curses.endwin()
sys.exit()
