<!-- GENERATED FILE - run: python update_data.py -->

# Commands

One command for each API operation. Arguments in `<>` are mandatory. Fields
marked "(required)" in the API can also be given through `--data`. See `--help`
for the accepted values. Common options:

- `-o, --output [table|json]`: output format (all commands)
- `--columns a,b,c`: fields to show in table output (all commands)
- `--all`: fetch every page, starting from the first (paginated lists)
- `--data JSON`: request body as JSON, `@file` or `@-` for stdin (commands with a body)
- `-y, --yes`: do not ask for confirmation (delete commands)

## arp-entries

- `netdoc arp-entries get <id>` - Get ARP entry details
- `netdoc arp-entries list` - List ARP entries
  - Options: `--device`, `--ip-address`, `--mac-address`, `--ordering`, `--page`, `--page-size`, `--search`, `--snapshot`, `--vrf`, `--all`

## audit-logs

- `netdoc audit-logs get <id>` - Get audit log details
- `netdoc audit-logs list` - List audit logs
  - Options: `--action`, `--action-in`, `--created-at`, `--created-at-after`, `--created-at-before`, `--duration-ms-gte`, `--duration-ms-lte`, `--ordering`, `--page`, `--page-size`, `--resource-path`, `--resource-path-in`, `--search`, `--source-ip`, `--source-ip-in`, `--status-code`, `--status-code-gte`, `--status-code-lte`, `--tenant-id`, `--user-id`, `--all`

## canonical-devices

- `netdoc canonical-devices create` - Create canonical device
  - Options: `--label`, `--icon`, `--mgmt-address`, `--secondary-ip-addresses`, `--discovery-mode`, `--is-discoverable / --no-is-discoverable`, `--identifiers`, `--credential`, `--parent`, `--site`, `--role`, `--data`
  - Required fields: `label`, `identifiers`
- `netdoc canonical-devices delete <id>` - Delete canonical device
  - Options: `--yes`
- `netdoc canonical-devices get <id>` - Get canonical device details
- `netdoc canonical-devices history-list <id>` - Get device history
  - Options: `--created-at`, `--created-at-after`, `--created-at-before`, `--discovery-mode`, `--discovery-mode-in`, `--first-seen`, `--first-seen-after`, `--first-seen-before`, `--inactive-since`, `--inactive-since-after`, `--inactive-since-before`, `--is-active / --no-is-active`, `--is-discoverable / --no-is-discoverable`, `--label`, `--label-in`, `--last-seen`, `--last-seen-after`, `--last-seen-before`, `--mgmt-address`, `--mgmt-address-in`, `--ordering`, `--page`, `--page-size`, `--parent`, `--parent-label`, `--parent-label-in`, `--role`, `--role-in`, `--search`, `--site`, `--site-name`, `--site-name-in`, `--updated-at`, `--updated-at-after`, `--updated-at-before`, `--all`
- `netdoc canonical-devices list` - List canonical devices
  - Options: `--created-at`, `--created-at-after`, `--created-at-before`, `--discovery-mode`, `--discovery-mode-in`, `--first-seen`, `--first-seen-after`, `--first-seen-before`, `--inactive-since`, `--inactive-since-after`, `--inactive-since-before`, `--is-active / --no-is-active`, `--is-discoverable / --no-is-discoverable`, `--label`, `--label-in`, `--last-seen`, `--last-seen-after`, `--last-seen-before`, `--mgmt-address`, `--mgmt-address-in`, `--ordering`, `--page`, `--page-size`, `--parent`, `--parent-label`, `--parent-label-in`, `--role`, `--role-in`, `--search`, `--site`, `--site-name`, `--site-name-in`, `--updated-at`, `--updated-at-after`, `--updated-at-before`, `--all`
- `netdoc canonical-devices update <id>` - Update canonical device
  - Options: `--label`, `--icon`, `--mgmt-address`, `--secondary-ip-addresses`, `--discovery-mode`, `--is-discoverable / --no-is-discoverable`, `--identifiers`, `--credential`, `--parent`, `--site`, `--role`, `--data`

## canonical-endpoints

- `netdoc canonical-endpoints get <id>` - Get canonical endpoint details
- `netdoc canonical-endpoints history-list <id>` - Get endpoint history
  - Options: `--hypervisor-type`, `--instance-id`, `--is-active / --no-is-active`, `--ordering`, `--page`, `--page-size`, `--primary-hostname`, `--primary-mac`, `--search`, `--all`
- `netdoc canonical-endpoints list` - List canonical endpoints
  - Options: `--hypervisor-type`, `--instance-id`, `--is-active / --no-is-active`, `--ordering`, `--page`, `--page-size`, `--primary-hostname`, `--primary-mac`, `--search`, `--all`

## collectors

- `netdoc collectors delete <id>` - Delete collector
  - Options: `--yes`
- `netdoc collectors get <id>` - Get collector details
- `netdoc collectors list` - List collectors
  - Options: `--canonical-devices`, `--created-at`, `--created-at-after`, `--created-at-before`, `--is-active / --no-is-active`, `--last-heartbeat-at`, `--last-heartbeat-at-after`, `--last-heartbeat-at-before`, `--name`, `--name-in`, `--ordering`, `--page`, `--page-size`, `--search`, `--sites`, `--updated-at`, `--updated-at-after`, `--updated-at-before`, `--user`, `--version`, `--version-in`, `--all`
- `netdoc collectors update <id>` - Update collector
  - Options: `--is-active / --no-is-active`, `--scan-networks / --no-scan-networks`, `--canonical-devices`, `--sites`, `--domain-ranges`, `--network-ranges`, `--data`

## credentials

- `netdoc credentials create` - Create credential
  - Options: `--label`, `--description`, `--username`, `--ask-password`, `--ask-secret`, `--verify-cert / --no-verify-cert`, `--data`
  - Required fields: `label`
- `netdoc credentials delete <id>` - Delete credential
  - Options: `--yes`
- `netdoc credentials get <id>` - Get credential details
- `netdoc credentials list` - List credentials
  - Options: `--created-at`, `--created-at-after`, `--created-at-before`, `--label`, `--label-in`, `--ordering`, `--page`, `--page-size`, `--search`, `--updated-at`, `--updated-at-after`, `--updated-at-before`, `--username`, `--username-in`, `--verify-cert / --no-verify-cert`, `--all`
- `netdoc credentials update <id>` - Update credential
  - Options: `--label`, `--description`, `--username`, `--ask-password`, `--ask-secret`, `--verify-cert / --no-verify-cert`, `--data`

## devices

- `netdoc devices aggregation-member-state-reports-list <id>` - List device aggregation member state reports
- `netdoc devices cache-sources <id>` - Inspect current ARP, IPv6 ND, FDB and owned address sources
  - Options: `--expected-build`
- `netdoc devices from-canonical-device` - Fetch a device from its canonical device and snapshot
  - Options: `--canonical-device-id` (required), `--snapshot-id` (required)
- `netdoc devices get <id>` - Get device details
  - Options: `--page`, `--page-size`
- `netdoc devices interfaces-list <id>` - List device interfaces
  - Options: `--canonical-device-mgmt-address`, `--fqdn`, `--fqdn-in`, `--hostname`, `--hostname-in`, `--mgmt-address-in`, `--ordering`, `--page`, `--page-size`, `--platform`, `--platform-in`, `--search`, `--vendor`, `--all`
- `netdoc devices ip-forwarding-sources-list <id>` - Inspect current native IP forwarding controls
  - Options: `--snapshot`
- `netdoc devices ipv6-sources <id>` - devices_ipv6_sources_retrieve
  - Options: `--expected-build`
- `netdoc devices list` - List devices
  - Options: `--canonical-device-mgmt-address`, `--fqdn`, `--fqdn-in`, `--hostname`, `--hostname-in`, `--mgmt-address-in`, `--ordering`, `--page`, `--page-size`, `--platform`, `--platform-in`, `--search`, `--snapshot`, `--vendor`, `--all`
- `netdoc devices mtu-sources <id>` - Inspect current native MTU sources
  - Options: `--snapshot`
- `netdoc devices multi-chassis-lag-forwarding-reports-list <id>` - List device multi-chassis LAG forwarding reports
- `netdoc devices routes-list <id>` - List device routes
  - Options: `--canonical-device-mgmt-address`, `--fqdn`, `--fqdn-in`, `--hostname`, `--hostname-in`, `--mgmt-address-in`, `--ordering`, `--page`, `--page-size`, `--platform`, `--platform-in`, `--search`, `--vendor`, `--all`

## discoveries

- `netdoc discoveries cancel <id>` - Cancel a discovery
- `netdoc discoveries close <id>` - Close a discovery
- `netdoc discoveries create` - Create discovery run
- `netdoc discoveries devices-list <id>` - Get devices
  - Options: `--cancellation-requested-at`, `--cancellation-requested-at-after`, `--cancellation-requested-at-before`, `--completed-at`, `--completed-at-after`, `--completed-at-before`, `--created-at`, `--created-at-after`, `--created-at-before`, `--ordering`, `--origin`, `--page`, `--page-size`, `--search`, `--snapshot`, `--started-at`, `--started-at-after`, `--started-at-before`, `--status`, `--updated-at`, `--updated-at-after`, `--updated-at-before`, `--username-in`, `--all`
- `netdoc discoveries get <id>` - Get discovery run details
- `netdoc discoveries jobs-list <id>` - Get jobs
  - Options: `--cancellation-requested-at`, `--cancellation-requested-at-after`, `--cancellation-requested-at-before`, `--completed-at`, `--completed-at-after`, `--completed-at-before`, `--created-at`, `--created-at-after`, `--created-at-before`, `--ordering`, `--origin`, `--page`, `--page-size`, `--search`, `--snapshot`, `--started-at`, `--started-at-after`, `--started-at-before`, `--status`, `--updated-at`, `--updated-at-after`, `--updated-at-before`, `--username-in`, `--all`
- `netdoc discoveries list` - List discovery runs
  - Options: `--cancellation-requested-at`, `--cancellation-requested-at-after`, `--cancellation-requested-at-before`, `--completed-at`, `--completed-at-after`, `--completed-at-before`, `--created-at`, `--created-at-after`, `--created-at-before`, `--ordering`, `--origin`, `--page`, `--page-size`, `--search`, `--snapshot`, `--started-at`, `--started-at-after`, `--started-at-before`, `--status`, `--updated-at`, `--updated-at-after`, `--updated-at-before`, `--username-in`, `--all`
- `netdoc discoveries rerun <id>` - Run some devices again
  - Options: `--canonical-devices`, `--data`
  - Required fields: `canonical_devices`

## discovery-jobs

- `netdoc discovery-jobs logs-list <id>` - Get logs
  - Options: `--ordering`, `--page`, `--page-size`, `--search`, `--all`

## discovery-schedules

- `netdoc discovery-schedules create` - discovery_schedules_create
  - Options: `--name`, `--enabled / --no-enabled`, `--daily-time`, `--next-run-at`, `--data`
  - Required fields: `name`, `daily_time`
- `netdoc discovery-schedules delete <id>` - discovery_schedules_destroy
  - Options: `--yes`
- `netdoc discovery-schedules get <id>` - discovery_schedules_retrieve
- `netdoc discovery-schedules list` - discovery_schedules_list
  - Options: `--ordering`, `--page`, `--page-size`, `--search`, `--all`
- `netdoc discovery-schedules update <id>` - discovery_schedules_partial_update
  - Options: `--name`, `--enabled / --no-enabled`, `--daily-time`, `--next-run-at`, `--data`

## endpoints

- `netdoc endpoints by-device-list <device_id>` - Get endpoints by device
  - Options: `--discovered-on-device`, `--discovered-on-interface`, `--discovered-via`, `--endpoint-type`, `--ip`, `--mac`, `--name`, `--ordering`, `--page`, `--page-size`, `--search`, `--snapshot`, `--all`
- `netdoc endpoints get <id>` - Get endpoint details
- `netdoc endpoints list` - List endpoints
  - Options: `--discovered-on-device`, `--discovered-on-interface`, `--discovered-via`, `--endpoint-type`, `--ip`, `--mac`, `--name`, `--ordering`, `--page`, `--page-size`, `--search`, `--snapshot`, `--all`
- `netdoc endpoints search-list` - Search endpoints
  - Options: `--discovered-on-device`, `--discovered-on-interface`, `--discovered-via`, `--endpoint-type`, `--ip`, `--mac`, `--name`, `--ordering`, `--page`, `--page-size`, `--q`, `--search`, `--snapshot`, `--all`

## interfaces

- `netdoc interfaces effective-l2-forwarding-reports-list <id>` - Effective Layer 2 forwarding by VLAN
- `netdoc interfaces get <id>` - Get interface details
- `netdoc interfaces ip-forwarding-sources-list <id>` - Inspect current native IP forwarding controls
  - Options: `--snapshot`
- `netdoc interfaces list` - List interfaces
  - Options: `--admin-state`, `--device`, `--device-fqdn`, `--device-hostname`, `--device-fqdn-in`, `--interface-type`, `--name`, `--name-in`, `--oper-state`, `--ordering`, `--page`, `--page-size`, `--search`, `--switchport-mode`, `--all`
- `netdoc interfaces mtu-sources <id>` - Inspect current native MTU sources
  - Options: `--snapshot`
- `netdoc interfaces multi-chassis-lag-forwarding-reports-list <id>` - Interface multi-chassis LAG forwarding reports
- `netdoc interfaces vlan-forwarding-reports-list <id>` - Interface VLAN forwarding reports

## ip-addresses

- `netdoc ip-addresses get <id>` - Get IP address details
- `netdoc ip-addresses list` - List IP addresses
  - Options: `--address`, `--interface`, `--ordering`, `--page`, `--page-size`, `--search`, `--snapshot`, `--vrf`, `--all`

## logs

- `netdoc logs get <id>` - Get log details
- `netdoc logs list` - List logs
  - Options: `--collector`, `--correlation-id`, `--created-at`, `--created-at-after`, `--created-at-before`, `--device`, `--exception-type`, `--func-name`, `--hostname`, `--job`, `--level`, `--logger-name`, `--module`, `--object-id`, `--object-label`, `--object-type`, `--ordering`, `--page`, `--page-size`, `--process`, `--search`, `--tenant-id`, `--thread-name`, `--user-id`, `--username`, `--all`

## mac-entries

- `netdoc mac-entries get <id>` - Get MAC address details
- `netdoc mac-entries list` - List MAC addresses
  - Options: `--device`, `--mac-address`, `--ordering`, `--page`, `--page-size`, `--search`, `--snapshot`, `--vlan`, `--all`

## routes

- `netdoc routes get <id>` - Get route entry details
- `netdoc routes list` - List route entries
  - Options: `--device`, `--egress-disposition`, `--family`, `--is-best / --no-is-best`, `--native-origin`, `--next-hop`, `--ordering`, `--page`, `--page-size`, `--prefix`, `--protocol`, `--search`, `--selection`, `--snapshot`, `--vrf`, `--all`
- `netdoc routes lookup` - routes_lookup_retrieve
  - Options: `--destination` (required), `--device` (required), `--local-context-id` (required), `--snapshot` (required)

## sites

- `netdoc sites child-sites-list <id>` - Get child sites
  - Options: `--address-in`, `--city`, `--city-in`, `--country`, `--country-in`, `--created-at`, `--created-at-after`, `--created-at-before`, `--name`, `--name-in`, `--ordering`, `--page`, `--page-size`, `--region`, `--region-in`, `--search`, `--site-type`, `--updated-at`, `--updated-at-after`, `--updated-at-before`, `--all`
- `netdoc sites create` - Create site
  - Options: `--name`, `--site-type`, `--address`, `--city`, `--region`, `--country`, `--parent-site`, `--matching-rule`, `--sibling-order`, `--data`
  - Required fields: `name`
- `netdoc sites delete <id>` - Delete site
  - Options: `--yes`
- `netdoc sites get <id>` - Get site details
- `netdoc sites list` - List sites
  - Options: `--address-in`, `--city`, `--city-in`, `--country`, `--country-in`, `--created-at`, `--created-at-after`, `--created-at-before`, `--name`, `--name-in`, `--ordering`, `--page`, `--page-size`, `--region`, `--region-in`, `--search`, `--site-type`, `--updated-at`, `--updated-at-after`, `--updated-at-before`, `--all`
- `netdoc sites update <id>` - Update site
  - Options: `--name`, `--site-type`, `--address`, `--city`, `--region`, `--country`, `--parent-site`, `--matching-rule`, `--sibling-order`, `--data`

## snapshots

- `netdoc snapshots delete <id>` - Delete snapshot
  - Options: `--yes`
- `netdoc snapshots get <id>` - Get snapshot details
- `netdoc snapshots latest` - Latest snapshot
- `netdoc snapshots list` - List snapshots
  - Options: `--completed-at`, `--created-at`, `--label`, `--page`, `--page-size`, `--pinned / --no-pinned`, `--status`, `--updated-at`, `--all`
- `netdoc snapshots pin <id>` - Pin snapshot
- `netdoc snapshots stats <id>` - Get snapshot statistics
- `netdoc snapshots unpin <id>` - Unpin snapshot
- `netdoc snapshots update <id>` - Update snapshot
  - Options: `--label`, `--description`, `--pinned / --no-pinned`, `--data`

## tenants

- `netdoc tenants create` - Create tenant
  - Options: `--name`, `--is-active / --no-is-active`, `--log-retention-days`, `--discovery-timeout-minutes`, `--max-snapshots`, `--snapshot-retention-days`, `--data`
  - Required fields: `name`
- `netdoc tenants current` - Get current user's tenant details
- `netdoc tenants delete <id>` - Delete tenant
  - Options: `--yes`
- `netdoc tenants get <id>` - Get tenant details
- `netdoc tenants list` - List tenants
  - Options: `--created-at`, `--created-at-after`, `--created-at-before`, `--is-active / --no-is-active`, `--max-snapshots`, `--max-snapshots-gte`, `--max-snapshots-lte`, `--name`, `--name-in`, `--ordering`, `--page`, `--page-size`, `--search`, `--updated-at`, `--updated-at-after`, `--updated-at-before`, `--all`
- `netdoc tenants update <id>` - Update tenant
  - Options: `--name`, `--is-active / --no-is-active`, `--log-retention-days`, `--discovery-timeout-minutes`, `--max-snapshots`, `--snapshot-retention-days`, `--data`

## topology

- `netdoc topology build` - Trigger a Topology Projection (re)build
  - Options: `--snapshot`, `--data`
  - Required fields: `snapshot`
- `netdoc topology findings-get <finding_id>` - Inspect one typed Topology finding
  - Options: `--expected-build`, `--snapshot`
- `netdoc topology findings-list` - Inspect active typed Topology findings
  - Options: `--expected-build`, `--snapshot`
- `netdoc topology list` - Get the active Topology Projection
  - Options: `--expected-build`, `--snapshot`, `--topology-layer` (required)
- `netdoc topology nodes-effective-mtu <node_id>` - Inspect scoped Effective MTU in the active Topology Projection
  - Options: `--expected-build` (required), `--interface`, `--scope` (required), `--snapshot`
- `netdoc topology nodes-get <node_id>` - Inspect one Topology Node
  - Options: `--expected-build`, `--snapshot`
- `netdoc topology nodes-glbp-sources-list <node_id>` - Inspect winning native GLBP sources for a Device
  - Options: `--expected-build`, `--snapshot`
- `netdoc topology nodes-hsrp-sources-list <node_id>` - Inspect winning native HSRP sources for a Device
  - Options: `--expected-build`, `--snapshot`
- `netdoc topology nodes-ip-forwarding <node_id>` - Inspect IP Forwarding Enablement in the active Topology Projection
  - Options: `--control`, `--expected-build` (required), `--family` (required), `--interface`, `--snapshot`
- `netdoc topology nodes-l2-paths <node_id>` - Inspect supported Broadcast Domain crossings
  - Options: `--expected-build`, `--snapshot`
- `netdoc topology nodes-subnet-sources <node_id>` - Inspect Subnet source addresses and Interface state reports
  - Options: `--expected-build`, `--snapshot`
- `netdoc topology nodes-vrrp-sources-list <node_id>` - Inspect winning native VRRP sources for a Device
  - Options: `--expected-build`, `--snapshot`
- `netdoc topology relationships-get <relationship_id>` - Inspect one Topology Relationship
  - Options: `--expected-build`, `--snapshot`

## users

- `netdoc users create` - Create user
  - Options: `--username`, `--ask-password`, `--is-active / --no-is-active`, `--role`, `--first-name`, `--last-name`, `--email`, `--data`
  - Required fields: `username`, `password`
- `netdoc users current` - Get current user's details
- `netdoc users current-update` - Update current user's details
  - Options: `--first-name`, `--last-name`, `--ask-password`, `--data`
- `netdoc users delete <id>` - Delete user
  - Options: `--yes`
- `netdoc users get <id>` - Get user details
- `netdoc users list` - List users
  - Options: `--created-at`, `--created-at-after`, `--created-at-before`, `--email`, `--email-in`, `--first-name`, `--first-name-in`, `--is-active / --no-is-active`, `--last-login`, `--last-login-after`, `--last-login-before`, `--last-name`, `--last-name-in`, `--ordering`, `--page`, `--page-size`, `--role`, `--role-in`, `--search`, `--updated-at`, `--updated-at-after`, `--updated-at-before`, `--username`, `--username-in`, `--all`
- `netdoc users update <id>` - Update user
  - Options: `--username`, `--ask-password`, `--is-active / --no-is-active`, `--role`, `--first-name`, `--last-name`, `--email`, `--data`

## vlans

- `netdoc vlans get <id>` - Get VLAN details
- `netdoc vlans list` - List VLANs
  - Options: `--device`, `--ordering`, `--page`, `--page-size`, `--search`, `--snapshot`, `--state`, `--vlan-id`, `--all`

## vrfs

- `netdoc vrfs get <id>` - Get VRF details
- `netdoc vrfs ip-forwarding-sources-list <id>` - Inspect current native IP forwarding controls
  - Options: `--snapshot`
- `netdoc vrfs list` - List VRFs
  - Options: `--device`, `--name`, `--ordering`, `--page`, `--page-size`, `--search`, `--snapshot`, `--all`
