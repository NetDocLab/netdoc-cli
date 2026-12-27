"""Device outputs, reduced from the netdoc-sdk integration tests."""

RAW_SHOW_VERSION = (
    'Cisco IOS Software, Catalyst 4500 L3 Switch Software (cat4500e-ENTSERVICESK9-M), Version '
    '12.2(54)SG1, RELEASE SOFTWARE (fc1)\n'
    'Technical Support: http://www.cisco.com/techsupport\n'
    'Copyright (c) 1986-2011 by Cisco Systems, Inc.\n'
    'Compiled Thu 27-Jan-11 12:07 by prod_rel_team\n'
    'Image text-base: 0x10000000, data-base: 0x12E16D24\n'
    'ROM: 12.2(44r)SG9\n'
    'Hobgoblin Revision 20, Fortooine Revision 1.22\n'
    'router1 uptime is 2 years, 31 weeks, 6 days, 9 hours, 55 minutes\n'
    'System returned to ROM by reload\n'
    'System restarted at 09:09:22 UTC Tue Apr 9 2013\n'
    'System image file is "bootflash:cat4500e-entservicesk9-mz.122-54.SG1.bin"\n'
    'cisco WS-C4948E (MPC8548) processor (revision 4) with 1048576K bytes of memory.\n'
    'Processor board ID CAT1451S15C\n'
    'MPC8548 CPU at 1GHz, Cisco Catalyst 4948E\n'
    'Last reset from Reload\n'
    '17 Virtual Ethernet interfaces\n'
    '48 Gigabit Ethernet interfaces\n'
    '4 Ten Gigabit Ethernet interfaces\n'
    '511K bytes of non-volatile configuration memory.\n'
    'Configuration register is 0x2102'
)

PARSED_SHOW_VERSION = [
    {
        'config_register': '0x2102',
        'hardware': ['WS-C4948E'],
        'hostname': 'router1',
        'mac_address': [],
        'release': 'fc1',
        'reload_reason': 'reload',
        'restarted': '09:09:22 UTC Tue Apr 9 2013',
        'rommon': '12.2(44r)SG9',
        'running_image': 'cat4500e-entservicesk9-mz.122-54.SG1.bin',
        'serial': ['CAT1451S15C'],
        'software_image': 'cat4500e-ENTSERVICESK9-M',
        'uptime': '2 years, 31 weeks, 6 days, 9 hours, 55 minutes',
        'uptime_days': '6',
        'uptime_hours': '9',
        'uptime_minutes': '55',
        'uptime_weeks': '31',
        'uptime_years': '2',
        'version': '12.2(54)SG1',
    }
]

RAW_SHOW_INTERFACES = (
    '\n'
    'GigabitEthernet0/0 is reset, line protocol is down (notconnect)\n'
    '  Hardware is iGbE, address is fa16.3e57.336f (bia fa16.3e57.336f)\n'
    '  MTU 1500 bytes, BW 1000000 Kbit/sec, DLY 10 usec,\n'
    '     reliability 255/255, txload 1/255, rxload 1/255\n'
    '  Encapsulation ARPA, loopback not set\n'
    '  Keepalive set (10 sec)\n'
    '  Unknown, Unknown, link type is auto, media type is unknown media type\n'
    '  output flow-control is unsupported, input flow-control is unsupported\n'
    '  Auto-duplex, Auto-speed, link type is auto, media type is unknown\n'
    '  input flow-control is off, output flow-control is unsupported\n'
    '  ARP type: ARPA, ARP Timeout 04:00:00\n'
    '  Last input 1d21h, output 1d21h, output hang never\n'
    '  Last clearing of "show interface" counters never\n'
    '  Input queue: 0/75/0/0 (size/max/drops/flushes); Total output drops: 0\n'
    '  Queueing strategy: fifo\n'
    '  Output queue: 0/0 (size/max)\n'
    '  5 minute input rate 0 bits/sec, 0 packets/sec\n'
    '  5 minute output rate 0 bits/sec, 0 packets/sec\n'
    '     324 packets input, 48614 bytes, 0 no buffer\n'
    '     Received 0 broadcasts (0 multicasts)\n'
    '     0 runts, 0 giants, 0 throttles\n'
    '     0 input errors, 0 CRC, 0 frame, 0 overrun, 0 ignored\n'
    '     0 watchdog, 0 multicast, 0 pause input\n'
    '     703 packets output, 62737 bytes, 0 underruns\n'
    '     0 output errors, 0 collisions, 2 interface resets\n'
    '     0 unknown protocol drops\n'
    '     0 babbles, 0 late collision, 0 deferred\n'
    '     0 lost carrier, 0 no carrier, 0 pause output\n'
    '     0 output buffer failures, 0 output buffers swapped out'
)

PARSED_SHOW_INTERFACES = [
    {
        'abort': '',
        'bandwidth': '1000000 Kbit',
        'bia': 'fa16.3e57.336f',
        'crc': '0',
        'delay': '10 usec',
        'description': '',
        'duplex': 'Auto-duplex',
        'encapsulation': 'ARPA',
        'frame': '0',
        'giants': '0',
        'hardware_type': 'iGbE',
        'input_errors': '0',
        'input_packets': '324',
        'input_pps': '0',
        'input_rate': '0',
        'interface': 'GigabitEthernet0/0',
        'ip_address': '',
        'last_input': '1d21h',
        'last_output': '1d21h',
        'last_output_hang': 'never',
        'link_status': 'reset',
        'mac_address': 'fa16.3e57.336f',
        'media_type': 'unknown',
        'mtu': '1500',
        'output_errors': '0',
        'output_packets': '703',
        'output_pps': '0',
        'output_rate': '0',
        'overrun': '0',
        'prefix_length': '',
        'protocol_status': 'down (notconnect)',
        'queue_drops': '0',
        'queue_flushes': '0',
        'queue_max': '75',
        'queue_output_drops': '0',
        'queue_size': '0',
        'queue_strategy': 'fifo',
        'runts': '0',
        'speed': 'Auto-speed',
        'vlan_id': '',
        'vlan_id_inner': '',
        'vlan_id_outer': '',
    },
    {
        'abort': '',
        'bandwidth': '1000000 Kbit',
        'bia': 'fa16.3e4f.41cc',
        'crc': '0',
        'delay': '10 usec',
        'description': 'to iosvl2-2',
        'duplex': 'Auto-duplex',
        'encapsulation': 'ARPA',
        'frame': '0',
        'giants': '0',
        'hardware_type': 'iGbE',
        'input_errors': '0',
        'input_packets': '83',
        'input_pps': '0',
        'input_rate': '0',
        'interface': 'GigabitEthernet0/1',
        'ip_address': '',
        'last_input': '1d21h',
        'last_output': '00:00:02',
        'last_output_hang': 'never',
        'link_status': 'up',
        'mac_address': 'fa16.3e4f.41cc',
        'media_type': 'unknown',
        'mtu': '1500',
        'output_errors': '0',
        'output_packets': '15513',
        'output_pps': '0',
        'output_rate': '0',
        'overrun': '0',
        'prefix_length': '',
        'protocol_status': 'up (connected)',
        'queue_drops': '0',
        'queue_flushes': '0',
        'queue_max': '75',
        'queue_output_drops': '0',
        'queue_size': '0',
        'queue_strategy': 'fifo',
        'runts': '0',
        'speed': 'Auto-speed',
        'vlan_id': '',
        'vlan_id_inner': '',
        'vlan_id_outer': '',
    },
]

RAW_PAYLOAD = {
    'raw_outputs': {
        'show version': RAW_SHOW_VERSION,
        'show interfaces': RAW_SHOW_INTERFACES,
    },
    'parsed_outputs': {
        'show version': PARSED_SHOW_VERSION,
        'show interfaces': PARSED_SHOW_INTERFACES,
    },
}
