<!-- GENERATED FILE - run: python update_data.py -->

# Commands


## arp-entries

- `netdoc arp-entries get <id>` - Get ARP entry details
- `netdoc arp-entries list` - List ARP entries

## audit-logs

- `netdoc audit-logs get <id>` - Get audit log details
- `netdoc audit-logs list` - List audit logs

## canonical-devices

- `netdoc canonical-devices create` - Create canonical device
- `netdoc canonical-devices delete <id>` - Delete canonical device
- `netdoc canonical-devices get <id>` - Get canonical device details
- `netdoc canonical-devices history-list <id>` - Get device history
- `netdoc canonical-devices list` - List canonical devices
- `netdoc canonical-devices update <id>` - Update canonical device

## canonical-endpoints

- `netdoc canonical-endpoints get <id>` - Get canonical endpoint details
- `netdoc canonical-endpoints history-list <id>` - Get endpoint history
- `netdoc canonical-endpoints list` - List canonical endpoints

## collectors

- `netdoc collectors delete <id>` - Delete collector
- `netdoc collectors get <id>` - Get collector details
- `netdoc collectors list` - List collectors
- `netdoc collectors update <id>` - Update collector

## credentials

- `netdoc credentials create` - Create credential
- `netdoc credentials delete <id>` - Delete credential
- `netdoc credentials get <id>` - Get credential details
- `netdoc credentials list` - List credentials
- `netdoc credentials update <id>` - Update credential

## devices

- `netdoc devices aggregation-member-state-reports-list <id>` - List device aggregation member state reports
- `netdoc devices cache-sources <id>` - Inspect current ARP, IPv6 ND, FDB and owned address sources
- `netdoc devices from-canonical-device` - Fetch a device from its canonical device and snapshot
- `netdoc devices get <id>` - Get device details
- `netdoc devices interfaces-list <id>` - List device interfaces
- `netdoc devices ip-forwarding-sources-list <id>` - Inspect current native IP forwarding controls
- `netdoc devices ipv6-sources <id>` - devices_ipv6_sources_retrieve
- `netdoc devices list` - List devices
- `netdoc devices mtu-sources <id>` - Inspect current native MTU sources
- `netdoc devices multi-chassis-lag-forwarding-reports-list <id>` - List device multi-chassis LAG forwarding reports
- `netdoc devices routes-list <id>` - List device routes

## discoveries

- `netdoc discoveries cancel <id>` - Cancel a discovery
- `netdoc discoveries create` - Create discovery run
- `netdoc discoveries get <id>` - Get discovery run details
- `netdoc discoveries jobs-list <id>` - Get jobs
- `netdoc discoveries list` - List discovery runs

## discovery-jobs

- `netdoc discovery-jobs logs-list <id>` - Get logs

## discovery-schedules

- `netdoc discovery-schedules create` - discovery_schedules_create
- `netdoc discovery-schedules delete <id>` - discovery_schedules_destroy
- `netdoc discovery-schedules get <id>` - discovery_schedules_retrieve
- `netdoc discovery-schedules list` - discovery_schedules_list
- `netdoc discovery-schedules update <id>` - discovery_schedules_partial_update

## endpoints

- `netdoc endpoints by-device-list <device_id>` - Get endpoints by device
- `netdoc endpoints get <id>` - Get endpoint details
- `netdoc endpoints list` - List endpoints
- `netdoc endpoints search-list` - Search endpoints

## interfaces

- `netdoc interfaces effective-l2-forwarding-reports-list <id>` - Effective Layer 2 forwarding by VLAN
- `netdoc interfaces get <id>` - Get interface details
- `netdoc interfaces ip-forwarding-sources-list <id>` - Inspect current native IP forwarding controls
- `netdoc interfaces list` - List interfaces
- `netdoc interfaces mtu-sources <id>` - Inspect current native MTU sources
- `netdoc interfaces multi-chassis-lag-forwarding-reports-list <id>` - Interface multi-chassis LAG forwarding reports
- `netdoc interfaces vlan-forwarding-reports-list <id>` - Interface VLAN forwarding reports

## ip-addresses

- `netdoc ip-addresses get <id>` - Get IP address details
- `netdoc ip-addresses list` - List IP addresses

## logs

- `netdoc logs get <id>` - Get audit log details
- `netdoc logs list` - List logs

## mac-entries

- `netdoc mac-entries get <id>` - Get MAC address details
- `netdoc mac-entries list` - List MAC addresses

## routes

- `netdoc routes get <id>` - Get route entry details
- `netdoc routes list` - List route entries
- `netdoc routes lookup` - routes_lookup_retrieve

## sites

- `netdoc sites child-sites-list <id>` - Get child sites
- `netdoc sites create` - Create site
- `netdoc sites delete <id>` - Delete site
- `netdoc sites get <id>` - Get site details
- `netdoc sites list` - List sites
- `netdoc sites update <id>` - Update site

## snapshots

- `netdoc snapshots delete <id>` - Delete snapshot
- `netdoc snapshots get <id>` - Get snapshot details
- `netdoc snapshots latest` - Latest snapshot
- `netdoc snapshots list` - List snapshots
- `netdoc snapshots pin <id>` - Pin snapshot
- `netdoc snapshots stats <id>` - Get snapshot statistics
- `netdoc snapshots unpin <id>` - Unpin snapshot
- `netdoc snapshots update <id>` - Update snapshot

## tenants

- `netdoc tenants create` - Create tenant
- `netdoc tenants current` - Get current user's tenant details
- `netdoc tenants delete <id>` - Delete tenant
- `netdoc tenants get <id>` - Get tenant details
- `netdoc tenants list` - List tenants
- `netdoc tenants update <id>` - Update tenant

## topology

- `netdoc topology build` - Trigger a Topology Projection (re)build
- `netdoc topology findings-get <finding_id>` - Inspect one typed Topology finding
- `netdoc topology findings-list` - Inspect active typed Topology findings
- `netdoc topology list` - Get the active Topology Projection
- `netdoc topology nodes-effective-mtu <node_id>` - Inspect scoped Effective MTU in the active Topology Projection
- `netdoc topology nodes-get <node_id>` - Inspect one Topology Node
- `netdoc topology nodes-glbp-sources-list <node_id>` - Inspect winning native GLBP sources for a Device
- `netdoc topology nodes-hsrp-sources-list <node_id>` - Inspect winning native HSRP sources for a Device
- `netdoc topology nodes-ip-forwarding <node_id>` - Inspect IP Forwarding Enablement in the active Topology Projection
- `netdoc topology nodes-l2-paths <node_id>` - Inspect supported Broadcast Domain crossings
- `netdoc topology nodes-subnet-sources <node_id>` - Inspect Subnet source addresses and Interface state reports
- `netdoc topology nodes-vrrp-sources-list <node_id>` - Inspect winning native VRRP sources for a Device
- `netdoc topology relationships-get <relationship_id>` - Inspect one Topology Relationship

## users

- `netdoc users create` - Create user
- `netdoc users current` - Get current user's details
- `netdoc users current-update` - Update current user's details
- `netdoc users delete <id>` - Delete tenant
- `netdoc users get <id>` - Get user details
- `netdoc users list` - List users
- `netdoc users update <id>` - Update user

## vlans

- `netdoc vlans get <id>` - Get VLAN details
- `netdoc vlans list` - List VLANs

## vrfs

- `netdoc vrfs get <id>` - Get VRF details
- `netdoc vrfs ip-forwarding-sources-list <id>` - Inspect current native IP forwarding controls
- `netdoc vrfs list` - List VRFs
