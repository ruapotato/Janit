#
# spec file for package myjanit
#
# Copyright (c) 2018 SUSE LINUX GmbH, Nuernberg, Germany.
#
# All modifications and additions to the file contributed by third parties
# remain the property of their copyright owners, unless otherwise agreed
# upon. The license for this file, and modifications and additions to the
# file, is the same license as for the pristine package itself (unless the
# license for the pristine package is not an Open Source License, in which
# case the license is the MIT License). An "Open Source License" is a
# license that conforms to the Open Source Definition (Version 1.9)
# published by the Open Source Initiative.

# Please submit bugfixes or comments via http://bugs.opensuse.org/
#

Name:           janit
Version:        1
Release:        0
Summary:        An Advance Bash Script for MySQL Database Backup

Group:          TecAdmin
BuildArch:      noarch
License:        GPL
URL:            http://chimeraos.com/
Source0:        janit-1.0.tar.gz

%description
Write some description about your package here

%prep
%setup -q
%build
%install
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit/plugins
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit/bin
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit/Examples
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit/Examples/Configs
install -m 0755 -d $RPM_BUILD_ROOT/usr/share/janit/Examples/Configs/serial

install -m 0755 janit.py $RPM_BUILD_ROOT/usr/share/janit/janit.py
install -m 0644 README.md $RPM_BUILD_ROOT/usr/share/janit/README.md

#only need r/w for root and just read for others
install -m 0644 plugins/displayCORE.py $RPM_BUILD_ROOT/usr/share/janit/plugins/displayCORE.py
install -m 0644 plugins/ewmhCORE.py $RPM_BUILD_ROOT/usr/share/janit/plugins/ewmhCORE.py
install -m 0644 plugins/bashCORE.py $RPM_BUILD_ROOT/usr/share/janit/plugins/bashCORE.py
install -m 0644 plugins/menuCORE.py $RPM_BUILD_ROOT/usr/share/janit/plugins/menuCORE.py
install -m 0644 plugins/funCMDs.py $RPM_BUILD_ROOT/usr/share/janit/plugins/funCMDs.py
install -m 0644 plugins/chrootCORE.py $RPM_BUILD_ROOT/usr/share/janit/plugins/chrootCORE.py
install -m 0644 plugins/serialCMDs.py $RPM_BUILD_ROOT/usr/share/janit/plugins/serialCMDs.py
install -m 0644 plugins/exampleCMDs.py $RPM_BUILD_ROOT/usr/share/janit/plugins/exampleCMDs.py
install -m 0644 plugins/sshCMDs.py $RPM_BUILD_ROOT/usr/share/janit/plugins/sshCMDs.py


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
* Tue Oct 24 2017 Rahul Kumar  1.0.0
  - Initial rpm release
