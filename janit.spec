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


# spec file for package myjanit

Name:           janit
Version:        1
Release:        18
Summary:        Terminal multiplexer and menu interface


Group:          TecAdmin
BuildArch:      noarch
License:        GPL
URL:            http://chimeraos.com/
Source0:        janit-1.0.tar.gz
Requires:       python3
Requires:       python3-setuptools
Requires:       python3-pyte
Requires:       python3-curses
Requires:       python3-ewmh
Recommends:     xautomation

%description
Write some description about your package here

%prep
%setup -q
%build
%install
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit/Janit
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit/bin
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit/Examples
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit/Examples/Configs
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit/Examples/Configs/serial

install -m 0755 janit.py $RPM_BUILD_ROOT/usr/share/janit/janit.py
install -m 0644 README.md $RPM_BUILD_ROOT/usr/share/janit/README.md

#only need r/w for root and just read for others
install -m 0644 Janit/__init__.py $RPM_BUILD_ROOT/usr/share/janit/Janit/__init__.py
install -m 0644 Janit/displayCORE.py $RPM_BUILD_ROOT/usr/share/janit/Janit/displayCORE.py
install -m 0644 Janit/ewmhCORE.py $RPM_BUILD_ROOT/usr/share/janit/Janit/ewmhCORE.py
install -m 0644 Janit/bashCORE.py $RPM_BUILD_ROOT/usr/share/janit/Janit/bashCORE.py
install -m 0644 Janit/menuCORE.py $RPM_BUILD_ROOT/usr/share/janit/Janit/menuCORE.py
install -m 0644 Janit/chrootCORE.py $RPM_BUILD_ROOT/usr/share/janit/Janit/chrootCORE.py
install -m 0644 Janit/serialCMDs.py $RPM_BUILD_ROOT/usr/share/janit/Janit/serialCMDs.py
install -m 0644 Janit/exampleCMDs.py $RPM_BUILD_ROOT/usr/share/janit/Janit/exampleCMDs.py
install -m 0644 Janit/sshCMDs.py $RPM_BUILD_ROOT/usr/share/janit/Janit/sshCMDs.py
install -m 0644 Janit/funCMD.py $RPM_BUILD_ROOT/usr/share/janit/Janit/funCMD.py
install -m 0644 Janit/janitCORE.py $RPM_BUILD_ROOT/usr/share/janit/Janit/janitCORE.py
install -m 0644 Janit/liveusbCMDs.py $RPM_BUILD_ROOT/usr/share/janit/Janit/liveusbCMDs.py
install -m 0644 Janit/mouseCORE.py $RPM_BUILD_ROOT/usr/share/janit/Janit/mouseCORE.py
install -m 0644 Janit/nspawnCMD.py $RPM_BUILD_ROOT/usr/share/janit/Janit/nspawnCMD.py



install -m 0644 bin/bashServer.py $RPM_BUILD_ROOT/usr/share/janit/bin/bashServer.py
install -m 0644 bin/openJanit.sh $RPM_BUILD_ROOT/usr/share/janit/bin/openJanit.sh
install -m 0644 bin/setupChroots.sh $RPM_BUILD_ROOT/usr/share/janit/bin/setupChroots.sh
install -m 0644 bin/testCli.py $RPM_BUILD_ROOT/usr/share/janit/bin/testCli.py


install -m 0644 Examples/Configs/serial/bashrc.txt $RPM_BUILD_ROOT/usr/share/janit/Examples/Configs/serial/bashrc.txt
install -m 0644 Examples/Configs/serial/janit.cfg $RPM_BUILD_ROOT/usr/share/janit/Examples/Configs/serial/janit.cfg


#install -m 0644 README.md $RPM_BUILD_ROOT/etc/mydumpadmin/README.md
#install -m 0644 settings.conf $RPM_BUILD_ROOT/etc/mydumpadmin/settings.conf

%files
/usr/share/janit
/usr/share/janit/janit.py
#/etc/mydumpadmin/mysql-dump.sh
#/etc/mydumpadmin/README.md
#/etc/mydumpadmin/settings.conf

%changelog
* Sat Dec 29 2018 David Hamner  1.0.0
  - Initial rpm release
