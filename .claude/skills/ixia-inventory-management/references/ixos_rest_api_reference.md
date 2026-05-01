# Keysight Ixia Chassis API v2 - Endpoints Reference

## Table of Contents
1. [ApplicationUpdateService](#applicationupdateservice)
2. [BulkUpdateService](#bulkupdateservice)
3. [ApplicationCloudUpdateService](#applicationcloudupdateservice)
4. [AdminSystemRestoreService](#adminsystemrestoreservice)
5. [UpdatePrivacyNoticeService](#updateprivacynoticeservice)
6. [IxOSService](#ixosservice)
7. [SystemPrivacyNoticeService](#systemprivacynoticeservice)
8. [ScriptApiVersionsService](#scriptapiversionsservice)
9. [ApiVersionsService](#apiversionsservice)

---

## ApplicationUpdateService

Manages application (plugin) installation, uninstallation, and upload operations.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/admin/applications/operations/install` | POST | Install an application |
| `chassis/api/v2/admin/applications/operations/install/{asyncId}` | GET | Check installation status by async operation ID |
| `chassis/api/v2/admin/applications/operations/uninstall/all` | POST | Uninstall all applications |
| `chassis/api/v2/admin/applications/uploads` | GET | List all application uploads |
| `chassis/api/v2/admin/applications/uploads/operations/upload` | POST | Upload application file |
| `chassis/api/v2/admin/applications/uploads/operations/uploadUsingUrl` | POST | Upload application from URL |
| `chassis/api/v2/admin/applications/uploads/operations/uploadUsingUrl/{asyncId}` | GET | Check URL upload status |
| `chassis/api/v2/admin/applications/uploads/{uploadId}` | GET | Retrieve upload details by ID |
| `chassis/api/v2/admin/applications/uploads/{uploadId}/download` | GET | Download uploaded application |
| `chassis/api/v2/admin/applications/{plugin}/operations/uninstall` | POST | Uninstall specific plugin |
| `chassis/api/v2/admin/applications/{plugin}/operations/uninstall/{asyncId}` | GET | Check plugin uninstall status |

---

## BulkUpdateService

Handles bulk system discovery, authentication, and firmware/application updates across multiple chassis.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/admin/bulk/updates/eula` | GET | Retrieve EULA information |
| `chassis/api/v2/admin/bulk/updates/eula/operations/accept` | POST | Accept EULA terms |
| `chassis/api/v2/admin/bulk/updates/eula/operations/extract` | POST | Extract EULA content |
| `chassis/api/v2/admin/bulk/updates/eula/operations/extract/{asyncId}` | GET | Check EULA extraction status |
| `chassis/api/v2/admin/bulk/updates/eula/operations/extract/{asyncId}/result` | GET | Retrieve EULA extraction result |
| `chassis/api/v2/admin/bulk/updates/systems` | GET | List all systems in bulk update scope |
| `chassis/api/v2/admin/bulk/updates/systems/operations/addmultiple` | POST | Add multiple systems for bulk update |
| `chassis/api/v2/admin/bulk/updates/systems/operations/addmultiple/{asyncId}` | GET | Check add multiple status |
| `chassis/api/v2/admin/bulk/updates/systems/operations/addmultiple/{asyncId}/result` | GET | Retrieve add multiple result |
| `chassis/api/v2/admin/bulk/updates/systems/operations/discover` | POST | Auto-discover systems on network |
| `chassis/api/v2/admin/bulk/updates/systems/operations/discover/{asyncId}` | GET | Check discovery status |
| `chassis/api/v2/admin/bulk/updates/systems/operations/install` | POST | Install updates on all systems |
| `chassis/api/v2/admin/bulk/updates/systems/operations/install/{asyncId}` | GET | Check bulk install status |
| `chassis/api/v2/admin/bulk/updates/systems/operations/refreshstatus` | POST | Refresh status of all systems |
| `chassis/api/v2/admin/bulk/updates/systems/operations/refreshstatus/{asyncId}` | GET | Check refresh status operation |
| `chassis/api/v2/admin/bulk/updates/systems/operations/remove` | POST | Remove systems from bulk update |
| `chassis/api/v2/admin/bulk/updates/systems/{systemId}` | GET | Get details for specific system |
| `chassis/api/v2/admin/bulk/updates/systems/{systemId}/operations/authenticate` | POST | Authenticate to specific system |
| `chassis/api/v2/admin/bulk/updates/systems/{systemId}/operations/authenticate/{asyncId}` | GET | Check system authentication status |
| `chassis/api/v2/admin/bulk/updates/systems/{systemId}/operations/refreshstatus` | POST | Refresh status of specific system |
| `chassis/api/v2/admin/bulk/updates/systems/{systemId}/operations/refreshstatus/{asyncId}` | GET | Check system refresh status |

---

## ApplicationCloudUpdateService

Manages cloud-based application updates and installed package versions.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/admin/cloudupdates` | GET | List all cloud updates available |
| `chassis/api/v2/admin/cloudupdates/installedpackages` | GET | List all installed packages |
| `chassis/api/v2/admin/cloudupdates/installedpackages/{id}` | GET | Get details for installed package |
| `chassis/api/v2/admin/cloudupdates/installedpackages/{id}/versions` | GET | List all versions of installed package |
| `chassis/api/v2/admin/cloudupdates/installedpackages/{id}/versions/operations/remove` | POST | Remove specific package version |
| `chassis/api/v2/admin/cloudupdates/installedpackages/{id}/versions/operations/remove/{asyncId}` | GET | Check version removal status |
| `chassis/api/v2/admin/cloudupdates/operations/check` | POST | Check for available cloud updates |
| `chassis/api/v2/admin/cloudupdates/operations/check/{asyncId}` | GET | Check cloud update check status |
| `chassis/api/v2/admin/cloudupdates/operations/download` | POST | Download cloud updates |
| `chassis/api/v2/admin/cloudupdates/operations/download/{asyncId}` | GET | Check download progress |
| `chassis/api/v2/admin/cloudupdates/operations/install` | POST | Install cloud updates |
| `chassis/api/v2/admin/cloudupdates/operations/install/{asyncId}` | GET | Check cloud update install status |

---

## AdminSystemRestoreService

Handles system backup/restore operations and version management.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/admin/systemrestore/operations/upload` | POST | Upload system restore image |
| `chassis/api/v2/admin/systemrestore/versions` | GET | List all restore versions available |
| `chassis/api/v2/admin/systemrestore/versions/operations/activate/all` | POST | Activate all restore versions |
| `chassis/api/v2/admin/systemrestore/versions/operations/delete` | POST | Delete restore versions |
| `chassis/api/v2/admin/systemrestore/versions/operations/delete/all` | POST | Delete all restore versions |
| `chassis/api/v2/admin/systemrestore/versions/operations/delete/{asyncId}` | GET | Check delete operation status |
| `chassis/api/v2/admin/systemrestore/versions/operations/restart` | POST | Restart with restore version |
| `chassis/api/v2/admin/systemrestore/versions/operations/restart/{asyncId}` | GET | Check restart status |
| `chassis/api/v2/admin/systemrestore/versions/{versionId}/operations/activate` | POST | Activate specific restore version |
| `chassis/api/v2/admin/systemrestore/versions/{versionId}/operations/activate/{asyncId}` | GET | Check version activation status |
| `chassis/api/v2/admin/systemrestore/versions/{versionId}/operations/delete` | POST | Delete specific version |
| `chassis/api/v2/admin/systemrestore/versions/{versionId}/operations/delete/{asyncId}` | GET | Check version deletion status |

---

## UpdatePrivacyNoticeService

Manages privacy notice extraction for updates.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/admin/update/privacy-notice/operations/extract` | POST | Extract privacy notice from update |
| `chassis/api/v2/admin/update/privacy-notice/operations/extract/{asyncId}` | GET | Check extraction status |
| `chassis/api/v2/admin/update/privacy-notice/operations/extract/{asyncId}/result` | GET | Retrieve extracted privacy notice |

---

## IxOSService

Core IxOS operations including chassis, cards, ports, sensors, and performance monitoring.

### Chassis Operations

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/ixos` | GET | Get IxOS system information |
| `chassis/api/v2/ixos/$options` | GET | Get IxOS configuration options |
| `chassis/api/v2/ixos/chassis` | GET | List all chassis |
| `chassis/api/v2/ixos/chassis/{id}` | GET | Get chassis details by ID |
| `chassis/api/v2/ixos/chassis/{id}/$options` | GET | Get chassis configuration options |
| `chassis/api/v2/ixos/chassis/{id}/operations/forcesynctopology` | POST | Force sync chassis topology |
| `chassis/api/v2/ixos/chassis/{id}/operations/activatefeature` | POST | Activate licensed feature on chassis |
| `chassis/api/v2/ixos/chassis/{id}/operations/cleanupdiskspace` | POST | Clean up unused disk space |
| `chassis/api/v2/ixos/chassis/{id}/operations/collectlogs` | POST | Collect diagnostic logs from chassis |
| `chassis/api/v2/ixos/chassis/{id}/operations/collectlogs/{asyncId}` | GET | Check log collection status |
| `chassis/api/v2/ixos/chassis/{id}/operations/collectlogs/{asyncId}/result` | GET | Retrieve collected logs |
| `chassis/api/v2/ixos/chassis/{id}/operations/discovervirtualloadmodules` | POST | Discover virtual load modules |
| `chassis/api/v2/ixos/chassis/{id}/operations/hotswapemptyslot` | POST | Hot-swap empty card slot |
| `chassis/api/v2/ixos/chassis/{id}/operations/rebootchassis` | POST | Reboot chassis system |
| `chassis/api/v2/ixos/chassis/{id}/operations/retrievechassistime` | GET | Retrieve current chassis time |
| `chassis/api/v2/ixos/chassis/{id}/operations/retrievedhcpsettings` | GET | Get DHCP configuration |
| `chassis/api/v2/ixos/chassis/{id}/operations/retrievertlog` | GET | Retrieve RT (Real-Time) log |
| `chassis/api/v2/ixos/chassis/{id}/operations/setdhcpsettings` | POST | Configure DHCP settings |
| `chassis/api/v2/ixos/chassis/{id}/operations/setdhcpstatus` | POST | Enable/disable DHCP |
| `chassis/api/v2/ixos/chassis/{id}/operations/validatevirtualloadmodules` | POST | Validate virtual load modules |

### Card Operations

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/ixos/cardmodes` | GET | List all card modes |
| `chassis/api/v2/ixos/cardmodes/$options` | GET | Get card modes configuration options |
| `chassis/api/v2/ixos/cardmodes/{id}` | GET | Get card mode details |
| `chassis/api/v2/ixos/cardmodes/{id}/$options` | GET | Get card mode options |
| `chassis/api/v2/ixos/cardmodes/{id}/operations/setcurrent` | POST | Set current card mode |
| `chassis/api/v2/ixos/cards` | GET | List all cards in chassis |
| `chassis/api/v2/ixos/cards/{id}` | GET | Get card details by ID |
| `chassis/api/v2/ixos/cards/{id}/$options` | GET | Get card configuration options |
| `chassis/api/v2/ixos/cards/{id}/operations/hotswap` | POST | Hot-swap card |

### Port Operations

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/ixos/ports` | GET | List all ports |
| `chassis/api/v2/ixos/ports/{id}` | GET | Get port details by ID |
| `chassis/api/v2/ixos/ports/{id}/$options` | GET | Get port configuration options |
| `chassis/api/v2/ixos/ports/{id}/operations/clearownership` | POST | Clear port ownership |
| `chassis/api/v2/ixos/ports/{id}/operations/reboot` | POST | Reboot port |
| `chassis/api/v2/ixos/ports/{id}/operations/releaseownership` | POST | Release port ownership |
| `chassis/api/v2/ixos/ports/{id}/operations/resetfactorydefaults` | POST | Reset port to factory defaults |
| `chassis/api/v2/ixos/ports/{id}/operations/resetmodedefaults` | POST | Reset port mode defaults |
| `chassis/api/v2/ixos/ports/{id}/operations/retrieveeepromsettings` | GET | Get EEPROM configuration |
| `chassis/api/v2/ixos/ports/{id}/operations/setcoppermode` | POST | Set port to copper mode |
| `chassis/api/v2/ixos/ports/{id}/operations/setfibermode` | POST | Set port to fiber mode |
| `chassis/api/v2/ixos/ports/{id}/operations/setsgmiimode` | POST | Set port to SGMII mode |
| `chassis/api/v2/ixos/ports/{id}/operations/simulatecableconnect` | POST | Simulate cable connection (RX) |
| `chassis/api/v2/ixos/ports/{id}/operations/simulatecabledisconnect` | POST | Simulate cable disconnect (RX) |
| `chassis/api/v2/ixos/ports/{id}/operations/simulatetxcableconnect` | POST | Simulate cable connection (TX) |
| `chassis/api/v2/ixos/ports/{id}/operations/simulatetxcabledisconnect` | POST | Simulate cable disconnect (TX) |
| `chassis/api/v2/ixos/ports/{id}/operations/takeownership` | POST | Take ownership of port |

### Monitoring & Statistics

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/ixos/chassisstats` | GET | Get chassis statistics |
| `chassis/api/v2/ixos/chassisstats/{id}` | GET | Get specific chassis statistics |
| `chassis/api/v2/ixos/portstats` | GET | Get port statistics |
| `chassis/api/v2/ixos/portstats/{id}` | GET | Get specific port statistics |
| `chassis/api/v2/ixos/perfcounters` | GET | Get performance counters |
| `chassis/api/v2/ixos/sensors` | GET | List all temperature/environment sensors |
| `chassis/api/v2/ixos/sensors/{id}` | GET | Get sensor data by ID |

### Logging & Services

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/ixos/logs` | GET | List available logs |
| `chassis/api/v2/ixos/logs/{id}` | GET | Get log details |
| `chassis/api/v2/ixos/logs/{id}/operations/collect` | POST | Collect specific log |
| `chassis/api/v2/ixos/logs/{id}/operations/collect/{asyncId}` | GET | Check log collection status |
| `chassis/api/v2/ixos/logs/{id}/operations/collect/{asyncId}/result` | GET | Retrieve collected log |
| `chassis/api/v2/ixos/services` | GET | List all IxOS services |
| `chassis/api/v2/ixos/services/{id}` | GET | Get service details |
| `chassis/api/v2/ixos/services/{id}/operations/restart` | POST | Restart service |

### Hardware Components

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/ixos/transceivers` | GET | List all transceivers |
| `chassis/api/v2/ixos/transceivers/{id}` | GET | Get transceiver details |
| `chassis/api/v2/ixos/rgroups` | GET | List all resource groups |
| `chassis/api/v2/ixos/rgroups/$options` | GET | Get resource group options |
| `chassis/api/v2/ixos/rgroups/{id}` | GET | Get resource group details |
| `chassis/api/v2/ixos/rgroups/{id}/$options` | GET | Get resource group configuration |
| `chassis/api/v2/ixos/rgroups/{id}/operations/setcurrent` | POST | Set current resource group |

### Async Operations

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/ixos/operations` | GET | List all async operations |
| `chassis/api/v2/ixos/operations/{asyncId}` | GET | Get operation status by ID |
| `chassis/api/v2/ixos/operations/{asyncId}/result` | GET | Retrieve operation result |

---

## SystemPrivacyNoticeService

Manages system-level privacy notices and configurations.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/privacy-notice` | GET | Get privacy notice configuration |
| `chassis/api/v2/privacy-notice/document` | GET | Retrieve privacy notice document |
| `chassis/api/v2/privacy-notice/operations/clear` | POST | Clear privacy notice |
| `chassis/api/v2/privacy-notice/operations/clear/{asyncId}` | GET | Check clear operation status |
| `chassis/api/v2/privacy-notice/operations/configure` | POST | Configure privacy notice |
| `chassis/api/v2/privacy-notice/operations/configure/{asyncId}` | GET | Check configure operation status |

---

## ScriptApiVersionsService

Provides version information for script API.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/scriptapi/versions` | GET | Get available script API versions |

---

## ApiVersionsService

Provides version information for the REST API.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `chassis/api/v2/versions` | GET | Get available API versions |

---

## Notes

- Endpoints marked with `{asyncId}` follow async operation pattern for long-running tasks
- Use `{id}`, `{systemId}`, `{versionId}`, `{uploadId}`, `{plugin}` as path parameters
- `$options` endpoints typically return metadata about configurable properties
- Most administrative operations (install, reboot, etc.) are asynchronous and return an `asyncId` for status tracking
