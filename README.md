janit is a “command-line environment” (Yep... I made that up) . It gives you access to a proper menu/target based interface (EX: entering /path/to/potato.mp4, should give you a list of programs that can run mp4s) and is meant to be run along side xinit (x11) or Weston (Wayland) or Lavinder (Pre-alpha x11) 

Oh, and GPL3
By David Hamner

Want it?
git clone https://hackersgametoo@bitbucket.org/hackersgametoo/janit.git


Install
The only dependency is pyte
  pip install pyte # Or install my patched version (better support for w3m) https://github.com/ruapotato/pyte 
  you may also want to link janit.py to /usr/bin/janit (sudo ln -s /path/to/janit.py /usr/bin/janit)


Todo:

  key up and down (in menu and as history) 
  add target management (ttys will have its own bar to display the name.)
  show apps run more offten first (for auto comp) 
  breakout def from janit.py into plugins 
    
