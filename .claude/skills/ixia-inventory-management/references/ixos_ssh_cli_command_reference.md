# CLI Command Reference

This document provides a comprehensive list of available commands for the system, organized by category.

## Utils
| Command | Description |
| :--- | :--- |
| `cd [path]` | Change the directory path. |
| `clear screen` | Clears the terminal screen. |
| `disable password strong-password-policy` | Disables strong password policy. |
| `enable password strong-password-policy` | Enables strong password policy. |
| `exit` | Quit the CLI. |
| `help` | Displays the help. |
| `ls [target]` | List all the files present in the path. |
| `md5sum [-b] target` | Print or check MD5 (128-bit) checksums. |
| `mkdir dirname` | Create directory in the path. |
| `mv source target` | Move file to different location. |
| `pwd` | Print working directory. |
| `quit` | Quit the CLI. |
| `reset ssl-cert <web-server | web-apps>` | Reset SSL certificate: `web-server` for certificates uploaded from UI / `web-apps` for internal application certificates. |
| `rm [--force] target` | Delete the user specific file present in the path. |
| `scp [-f F] source [target]` | Copies file from chassis to remote location. |
| `set https-port <portNumber>` | Configures the HTTPS port. |
| `set mode <web-platform | bps-legacy>` | Activate application mode: Web Platform / BreakingPoint Legacy. |
| `set password min-length <length>` | Configure the minimum password length. |
| `show chassis status` | Print the chassis status. |
| `show eula [--follow]` | Display the End User License Agreement (EULA). |
| `show history [--script] [<command>]` | Lists previously entered commands. |
| `show https-port` | Displays the HTTPS port. |
| `show mode` | Display the active application mode. |
| `show password min-length` | Display the minimum password length. |
| `show password strong-password-policy` | Displays strong password policy. |
| `show top [--follow]` | Display Linux tasks (real-time view). |
| `show uptime` | Display chassis uptime. |
| `show welcome-screen` | Shows Welcome screen. |
| `sync date server <IP/hostname>` | Force NTP Update from provided server IP/Hostname. |
| `show ssh-public-keys` | Print all SSH public keys. |
| `install ssh-public-key` | Install a SSH public key for authentication. |
| `uninstall ssh-public-key [--all] [<index>]` | Uninstall an SSH public key. |
| `set MaxAuthTries <maxauthtries>` | Set maximum authentication retry attempts for SSH connections. |
| `show MaxAuthTries` | Show maximum authentication retry attempts for SSH connections. |

## Logs
| Command | Description |
| :--- | :--- |
| `collect-logs` | Collects chassis logs. Use ftp to retrieve the archive. |
| `show log [--latest] [--grep <string>] [--follow | --tail | --collect] <component> [<logName>]` | Open the specified log file. |
| `show log-files [--all] [<component>]` | Show all related log files. |
| `show forward-logs-servers` | Displays the configured log forwarding servers. |
| `show ixos auto-log-cleanup days-to-keep` | Displays the current value of days to keep logs. |
| `add forward-logs-server <remote_server> [<remote_port>]` | Adds a log forwarding server. |
| `show ixos auto-log-cleanup status` | Displays the current state of auto log cleanup. |
| `delete forward-logs-server <remote_server> [<remote_port>]` | Deletes a log forwarding server. |
| `enable ixos auto-log-cleanup` | Enables auto log cleanup functionality. |
| `disable ixos auto-log-cleanup` | Disables auto log cleanup functionality. |
| `set ixos auto-log-cleanup days-to-keep [number_of_days]` | Set days to keep (between 3 and 365). |

## Date
| Command | Description |
| :--- | :--- |
| `set date <mm/dd/yyyy>` | Changes the system date (US format). |
| `set time <hh:mm:ss>` | Set system time. |
| `set time-zone` | Set system timezone (interactive). |
| `show date` | Prints the system date and time. |

## IP Settings
| Command | Description |
| :--- | :--- |
| `add route <interface> <networkAddress>/<mask> <gateway>` | Add IPv4 route. |
| `add route6 <interface> <networkAddress>/<mask> <gateway>` | Add IPv6 route. |
| `debug --command [cmds]` | Runs available debug commands (e.g., `tcpdump`). |
| `delete route <networkAddress>/<mask> <gateway>` | Delete IPv4 route. |
| `delete route6 <networkAddress>/<mask> <gateway>` | Delete IPv6 route. |
| `ping [--count C] [--source S] <destination>` | Sends ICMP ECHO_REQUEST. |
| `ping6 [--count C] [--source S] <destination>` | Sends ICMPv6 ECHO_REQUEST. |
| `reset management-interface` | Reset management interface to defaults. |
| `set ip <interface> <IP/"dhcp"> [mask] [gw]` | Sets the IPv4 address or enables DHCP. |
| `set ip6 <interface> <IP/"dhcp"/"slaac"> [pfx] [gw]` | Sets the IPv6 address or enables DHCP/SLAAC. |
| `set ip6-lla <interface> <IP> [prefix]` | Sets the IPv6 link-local address. |
| `set proxy [--server <SOCKS4/5/WEB/OFF>] ...` | Sets the proxy client settings. |
| `show ip [--all] [--grep <str>] ...` | Displays the status of active interfaces. |
| `show proxy` | Displays the status of proxy clients. |
| `show routes [--grep <str>] [--v4] [--v6]` | Print the configured routes. |

## Services
| Command | Description |
| :--- | :--- |
| `restart-service [--verbose] [<service>]` | Restarts the specified service. |
| `show journal <service>` | Show the journal for the specified service. |
| `show services` | Displays all Services and their status. |

## Disk Space Management
| Command | Description |
| :--- | :--- |
| `cleanup-disk-space [-y] [<d>]` | Delete logs/diagnostics older than <d> days (default 1). |
| `show disk-space` | Shows disk space statistics. |

## Power-off Options
| Command | Description |
| :--- | :--- |
| `reboot chassis` | Reboots the machine. |
| `shutdown` | Power-off the machine. |

## License Management
| Command | Description |
| :--- | :--- |
| `show licenses [--floatingstats]` | Lists the licenses on the current license server. |

## IxServer Options
| Command | Description |
| :--- | :--- |
| `activate ixos feature <feature>` | Activate IxOS EEPROM feature. |
| `clear ownership [card_id] [port_id]` | Clears the ownership on a port. |
| `clix` | CLI to configure streams and generate traffic. |
| `hotswap-card card` | Hotswap a card. |
| `install clix <version>` | Install Clix. |
| `reboot port card_id port_id` | Reboot a port. |
| `runmsd-card card` | Run MSD on a card. |
| `set internal-subnet subnet` | Change the subnet used by the backplane interface. |
| `set port-lldp [...]` | Sets the attributes specified on port. |
| `show clix active-version` | Show the active clix version. |
| `show connections [-v]` | Lists established connections. |
| `show ixos uptime` | Get the server's uptime. |
| `show topology [<number>]` | Print the local topology in a tree structure. |
| `uninstall clix` | Uninstall specified Clix version. |
| `enable ixos clear-ownership-on-disconnect` | Enable auto-clearing ownership on disconnect. |
| `enable ixos data-collection` | Enable Keysight data collection. |
| `enable ixos default-ixserver-ixs` | Save and load current IxServer config at boot. |
| `enable ixos force-ownership` | Enable forcefully taking/clearing ownership. |
| `set lldp-peer-info enabled` | Enable LLDP peer info discovery. |
| `show ixos mandatory-user-ownership` | Show status for mandatory user ownership. |
| `set ixos ixserver-ixs-portability <version>` | Configure IxServer configuration portability. |
| `enable ixos debug-port port` | Open specified port. |
| `enable ixos extended-capture-mode` | Enable capture on all Novus ports (disables specific slots). |

## NTP Settings
| Command | Description |
| :--- | :--- |
| `add ntp-pool-server <IP/hostname>` | Add NTP pool server. |
| `add ntp-server <IP/hostname>` | Add NTP server. |
| `delete ntp-pool-server <IP/hostname | all>` | Delete NTP pool server. |
| `delete ntp-server <IP/hostname | all>` | Delete NTP server. |
| `show ntp-query <IP/hostname>` | Manual query of an NTP server. |
| `show ntp-servers` | Displays a list of known peers. |
| `show ntp-status [--ip]` | Displays peer hostnames and state summary. |

## DNS Settings
| Command | Description |
| :--- | :--- |
| `add dns-server <serverIP>` | Add a new DNS server. |
| `delete dns-server <serverIP>` | Remove the specified DNS server. |
| `set domain <domainName> | default` | Set local domain name. |
| `show dns-servers` | Show the configured DNS servers. |
| `show domain` | Show the domain name for this machine. |

## Password Management
| Command | Description |
| :--- | :--- |
| `set passwd` | Set login password for current user. |

## Sensors
| Command | Description |
| :--- | :--- |
| `show sensors` | Display thermal sensors' output. |

## Hostname Settings
| Command | Description |
| :--- | :--- |
| `set hostname <hostname>` | Set hostname (letters, digits, hyphen; max 63 chars). |
| `show hostname` | Print the machine's hostname. |

## IxOS Versions Management
| Command | Description |
| :--- | :--- |
| `disable ixos-client` | Stop ixos-client service. |
| `enable ixos-client` | Start ixos-client service. |
| `install ixos <version>` | Upgrade IxOS and dependent apps. |
| `install ixos-client` | Upgrade ixos-client to the current active version. Updates are automatically downloaded from the updates server. If the chassis lacks server access, use FTP (using Ixia CLI credentials) to copy the upgrade archive to the chassis. |
| `set ixos active-version <version>` | Set the IxOS active version. |
| `show ixos active-version` | Show the current active IxOS version. |
| `show ixos available-updates` | List all IxOS versions (online or offline) newer than the active one. |
| `show ixos installed-versions` | List all IxOS versions installed on the chassis. The active version is marked with an asterisk (*) and bolded. |
| `show ixos older-updates` | List all IxOS versions (online or offline) older than the active one. |
| `show ixos-client installed-versions` | Show the installed ixos-client version on the chassis. |
| `show ixos-client status` | Display the status of the ixos-client service. |
| `show ixtclserver active-version` | Show the active IxTclServer version. |
| `uninstall ixos <version> [<version> ...]` | Uninstall specified IxOS version(s). |
| `uninstall ixos-client [<version>]` | Uninstall a specified ixos-client version. |

## IxN-Protocols Management
| Command | Description |
|---|---|
| `install ixnprotocols <version>` | Upgrade IxNProtocols and all dependent applications. Updates are automatically downloaded from the server; if inaccessible, use FTP to copy the archive manually. |
| `set ixnprotocols active-version <version>` | Set the IxNProtocols active version. |
| `show ixnprotocols active-version` | Show the active IxNProtocols on the chassis. |
| `show ixnprotocols available-updates` | List all versions newer than the active one. |
| `show ixnprotocols installed-versions` | Show the installed IxNProtocols on the chassis. |
| `show ixnprotocols older-updates` | List all versions older than the active one. |
| `uninstall ixnprotocols <version> [<version> ...]` | Uninstall specified IxNProtocols version(s). |

## Debug & System Maintenance
| Command | Description |
|---|---|
| `create ixServer minidump` | Creates an ixServer minidump for collection by the logcollector. |
| `delete file ixserver-ixmd` | Delete the active IxServer's .ixmd file. |
| `delete file ixserver-ixs` | Delete the active IxServer's .ixs file. |
| `enable / disable ftp` | Toggle the FTP service for the current IxOS version. |
| `show ftp` | Show the FTP service status for the current IxOS version. |
| `enable / disable ixos core-dumps` | Toggle IxOS core dumps. |
| `enable / disable ixos high-volume-logs` | Toggle high-volume stat logging for IxOS. |
| `restore-to factory-defaults` | Erase all applications and data to restore the chassis to the factory image or the last conversion script. |
| `restore-to windows-chassis` | Restore the chassis to Windows. |
| `set ssh idle-timeout <timeout>` | Set idle timeout for SSH connections (affects CLI and TCL Server). |
| `show ssh idle-timeout` | View the current SSH idle timeout setting. |
| `enable / disable ixtclserver logging` | Toggle logging for all commands passing through IxTclServer. |
| `show ixtclserver logging` | Show the current status of IxTclServer logging. |

## Protocol & Mode Settings
### SNMP Configuration
| Command | Description |
|---|---|
| `set snmp status` | Enable or disable SNMP services. |
| `set snmp community` | Configure the SNMP community string (1–255 characters). |
| `set snmp trap-community` | Configure the SNMP trap community string. |
| `set snmp trap-server` | Configure the SNMP trap server. |
| `set snmp trap auth-failure` | Toggle SNMP traps for authentication failures. |
| `set snmp trap chassis-status` | Toggle SNMP traps for chassis status change events. |
| `show snmp [status \| community \| trap-community \| trap-server]` | Display the respective SNMP configuration or status. |
| `set snmp factory-defaults` | Restore SNMP configuration to factory settings. |

### Managed Mode & LTE
| Command | Description |
|---|---|
| `enable / disable managed-mode` | Toggle managed mode. |
| `@managed-mode [<command>]` | Enter the managed mode submenu or execute a specific command. |
| `@debug-registry-keys [<command>]` | Access the Debug Registry Keys submenu. |
| `@sector-monitor [<command>]` | Enter the LTE Sector Monitor submenu. |

### TCL & Voice
| Command | Description |
|---|---|
| `set tcl active-version <version>` | Set the TCL version used by IxTclServer. |
| `show tcl active-version` | Show the active TCL version. |
| `show tcl installed-versions` | Show all installed TCL versions. |
| `enable / disable ixos quality-of-voice` | Toggle the IxOS quality of voice virtual card. |
| `show ixos quality-of-voice` | Show status of the quality of voice card. |
***Legacy Support
| Command | Description |
|---|---|
| `uninstall bps legacy` | Uninstall legacy BPS components in Windows mode. |