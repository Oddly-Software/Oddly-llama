#!/bin/bash
# One-time setup, run by the owner with sudo (8 Dec 2026, owner approved admin access):
#   sudo bash research-handover/scripts/install-devcoredump-capture.sh
# The xe driver writes a crash report (devcoredump) on every engine reset, readable only by root and deleted
# after about five minutes. This installs a udev rule that copies each report to /var/crash/xe/ as soon as it
# appears, readable by the owner's group, so a reset during an unattended batch keeps its evidence.
# Undo: sudo rm /etc/udev/rules.d/90-xe-devcoredump.rules /usr/local/sbin/xe-devcoredump-save && sudo udevadm control --reload
set -e
[ "$(id -u)" = 0 ] || { echo "run with sudo"; exit 1; }
GROUP=${SUDO_USER:-root}
install -d -m 0750 -g "$GROUP" /var/crash/xe
cat > /usr/local/sbin/xe-devcoredump-save <<EOF
#!/bin/sh
# \$1 = devcoredump sysfs path (e.g. /devices/virtual/devcoredump/devcd1)
d=/sys\$1
out=/var/crash/xe/\$(date +%Y%m%d-%H%M%S)-\$(basename "\$1")
drv=\$(basename "\$(readlink -f "\$d/failing_device/driver" 2>/dev/null)")
cat "\$d/data" > "\$out.txt" 2>/dev/null
echo "driver=\$drv device=\$(readlink -f "\$d/failing_device")" > "\$out.info"
chgrp $GROUP "\$out.txt" "\$out.info"; chmod 0640 "\$out.txt" "\$out.info"
EOF
chmod 0755 /usr/local/sbin/xe-devcoredump-save
echo 'ACTION=="add", SUBSYSTEM=="devcoredump", RUN+="/usr/local/sbin/xe-devcoredump-save %p"' \
  > /etc/udev/rules.d/90-xe-devcoredump.rules
udevadm control --reload
echo "installed: crash reports will be copied to /var/crash/xe/"
