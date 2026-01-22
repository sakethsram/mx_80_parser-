import re
import json
import os
import sys
from dataclasses import asdict
from typing import Dict, Any 
from models import (
    ShowArpNoResolveEntry, ShowArpNoResolve,
    ShowVrrpSummaryAddress, ShowVrrpSummaryEntry, ShowVrrpSummary,
    ShowLldpNeighborsEntry, ShowLldpNeighbors,
    ShowBfdSessionEntry, ShowBfdSession,
    ShowRsvpNeighborEntry, ShowRsvpNeighbor,
    ShowRsvpSessionEntry, ShowRsvpSessionSection, ShowRsvpSession,
    ShowRouteTableInet0Entry, ShowRouteTableInet0,
    ShowRouteTableInet3NextHop, ShowRouteTableInet3Entry, ShowRouteTableInet3,
    ShowRouteTableMpls0NextHop, ShowRouteTableMpls0Entry, ShowRouteTableMpls0,
    ShowMplsInterfaceEntry, ShowMplsInterface,
    ShowMplsLspEntry, ShowMplsLspSection, ShowMplsLsp,
    ShowMplsLspP2mpEntry, ShowMplsLspP2mpGroup, ShowMplsLspP2mpSection, ShowMplsLspP2mp,
    ShowBgpSummaryTable, ShowBgpSummaryPeerRib, ShowBgpSummaryPeer, ShowBgpSummary,
    ShowBgpNeighborTable, ShowBgpNeighborEntry, ShowBgpNeighbor,
    ShowIsisAdjacencyTransition, ShowIsisAdjacencyEntry, ShowIsisAdjacencyExtensive,
    ShowRouteSummaryHighwater, ShowRouteSummaryProtocol, ShowRouteSummaryTable, ShowRouteSummary
)

def parse_show_arp_no_resolve(folder_path: str) -> Dict[str, Any]:
    """Parse 'show arp no-resolve | no-more' output"""
    with open(f"{folder_path}/show_arp_no-resolve_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    result = ShowArpNoResolve()
    
    pattern = r'([0-9a-f:]{17})\s+(\d+\.\d+\.\d+\.\d+)\s+(\S+)\s+(\S+)'
    for match in re.finditer(pattern, text_content, re.IGNORECASE):
        entry = ShowArpNoResolveEntry(
            mac_address=match.group(1),
            ip_address=match.group(2),
            interface=match.group(3),
            flags=match.group(4)
        )
        result.entries.append(entry)
    
    total_match = re.search(r'Total entries:\s*(\d+)', text_content)
    result.total_entries = int(total_match.group(1)) if total_match else len(result.entries)
    
    return asdict(result)

def parse_show_vrrp_summary(folder_path: str) -> Dict[str, Any]:
    """Parse 'show vrrp summary | no-more' output"""
    with open(f"{folder_path}/show_vrrp_summary_no-more.txt", "r") as fh:
        raw_output = fh.read()

    vrrp_result = ShowVrrpSummary()

    # Regex for main VRRP entry line
    header_pattern = re.compile(
        r'^(?P<interface>\S+)\s+'
        r'(?P<state>\S+)\s+'
        r'(?P<group>\d+)\s+'
        r'(?P<vr_state>\S+)\s+'
        r'(?P<vr_mode>\S+)\s+'
        r'(?P<addr_type>lcl|vip)\s+'
        r'(?P<address>\d+\.\d+\.\d+\.\d+)',
        re.IGNORECASE | re.MULTILINE
    )

    # Regex for continuation address lines (vip/lcl only)
    continuation_pattern = re.compile(
        r'^\s+(?P<addr_type>lcl|vip)\s+'
        r'(?P<address>\d+\.\d+\.\d+\.\d+)',
        re.IGNORECASE | re.MULTILINE
    )

    current_entry = None

    for line in raw_output.splitlines():
        header_match = header_pattern.match(line)
        if header_match:
            current_entry = ShowVrrpSummaryEntry(
                interface=header_match.group("interface"),
                state=header_match.group("state"),
                group=int(header_match.group("group")),
                vr_state=header_match.group("vr_state"),
                vr_mode=header_match.group("vr_mode"),
                addresses=[]
            )

            addr_obj = ShowVrrpSummaryAddress(
                type=header_match.group("addr_type"),
                address=header_match.group("address")
            )
            current_entry.addresses.append(addr_obj)
            vrrp_result.entries.append(current_entry)
            continue

        cont_match = continuation_pattern.match(line)
        if cont_match and current_entry:
            addr_obj = ShowVrrpSummaryAddress(
                type=cont_match.group("addr_type"),
                address=cont_match.group("address")
            )
            current_entry.addresses.append(addr_obj)

    return vrrp_result.to_dict()

def parse_show_lldp_neighbors(folder_path: str) -> Dict[str, Any]:
    """Parse 'show lldp neighbors | no-more' output"""
    with open(f"{folder_path}/show_lldp_neighbors_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    result = ShowLldpNeighbors()
    
    pattern = r'^(\S+)\s+(\S+)\s+([0-9a-f:]{17})\s+(\S+)\s+(.+)$'
    for match in re.finditer(pattern, text_content, re.MULTILINE):
        entry = ShowLldpNeighborsEntry(
            local_interface=match.group(1),
            parent_interface=match.group(2),
            chassis_id=match.group(3),
            port_info=match.group(4),
            system_name=match.group(5).strip()
        )
        result.entries.append(entry)
    
    return asdict(result)


def parse_show_bfd_session(folder_path: str) -> Dict[str, Any]:
    """Parse 'show bfd session | no-more' output"""
    with open(f"{folder_path}/show_bfd_session_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    
    result = ShowBfdSession()
    
    pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\S+)\s+(\S+)\s+([\d.]+)\s+([\d.]+)\s+(\d+)'
    for match in re.finditer(pattern, text_content):
        entry = ShowBfdSessionEntry(
            address=match.group(1),
            state=match.group(2),
            interface=match.group(3),
            detect_time=match.group(4),
            transmit_interval=match.group(5),
            multiplier=match.group(6)
        )
        result.entries.append(entry)
    
    summary_match = re.search(r'(\d+)\s+sessions?,\s+(\d+)\s+clients?', text_content)
    if summary_match:
        result.total_sessions = int(summary_match.group(1))
        result.total_clients = int(summary_match.group(2))
    
    return asdict(result)


def parse_show_rsvp_session(folder_path: str, filename: str = "show_rsvp_session_no-more.txt") -> Dict[str, Any]:
    """Parse 'show rsvp session' output (handles all variants)"""
    with open(f"{folder_path}/{filename}", 'r') as f:
        text_content = f.read()
    #print(text_content)
    
    # Clean up control characters like ---(more)---
    text_content = re.sub(r'---.more.---\s*\n', '', text_content)
    
    result = ShowRsvpSession()
    
    sections = re.split(r'\n(Ingress|Egress|Transit) RSVP:', text_content)
    
    for i in range(1, len(sections), 2):
        section_type = sections[i]
        section_content = sections[i + 1] if i + 1 < len(sections) else ""
        
        session_match = re.search(r'(\d+)\s+sessions?', section_content)
        total_sessions = int(session_match.group(1)) if session_match else 0
        
        section_obj = ShowRsvpSessionSection(
            section_type=section_type,
            total_sessions=total_sessions
        )
        
        # Parse entries - format is same for all sections
        pattern = r'^(\S+)\s+(\S+)\s+(Up|Down|DN|Dn)\s+(\d+)\s+(\d+\s+\S+|\d+)\s+(\S+)\s+(\S+)\s+(.+)$'
        for match in re.finditer(pattern, section_content, re.MULTILINE):
            entry = ShowRsvpSessionEntry(
                to=match.group(1),
                from_addr=match.group(2),
                state=match.group(3),
                rt=match.group(4),
                style=match.group(5).strip(),
                labelin=match.group(6),
                labelout=match.group(7),
                lspname=match.group(8).strip()
            )
            section_obj.entries.append(entry)
        
        # Parse totals
        totals_match = re.search(r'Total (\d+) displayed, Up (\d+), Down (\d+)', section_content)
        if totals_match:
            section_obj.total_displayed = int(totals_match.group(1))
            section_obj.total_up = int(totals_match.group(2))
            section_obj.total_down = int(totals_match.group(3))
        
        if section_type == "Ingress":
            result.ingress = section_obj
        elif section_type == "Egress":
            result.egress = section_obj
        elif section_type == "Transit":
            result.transit = section_obj
    
    return asdict(result)

def parse_show_rsvp_neighbor(folder_path: str) -> Dict[str, Any]:
    """Parse show rsvp neighbor no more output"""
    
    with open(f"{folder_path}/show_rsvp_neighbor_no_more.txt", "r") as f:
        text_content = f.read()
    
    print(text_content)
    
    result = ShowRsvpNeighbor()
    
    # Extract total neighbors
    total_match = re.search(r"RSVP neighbor.*\s+(\d+)\s+learned", text_content)
    if total_match:
        result.total_neighbors = int(total_match.group(1))
    
    # Parse neighbor entries
    pattern = r"(\d+\.\d+\.\d+\.\d+)\s+(\d+)\s+(\w+)\s+(\d+\w+)\s+(\d+)\s+(\d+/\d+)\s+(\d+)\s+(\d+)"
    
    for match in re.finditer(pattern, text_content, re.MULTILINE):
        entry = ShowRsvpNeighborEntry(
            address=match.group(1),
            idle=match.group(2),
            up_dn=match.group(3),
            last_change=match.group(4).strip(),
            hello_interval=match.group(5),
            hello_tx_rx=match.group(6),
            msg_rcvd=match.group(7)
        )
        result.entries.append(entry)
    
    return asdict(result)


def parse_show_route_table_inet3(folder_path: str) -> Dict[str, Any]:
    """Parse 'show route table inet.3 | no-more' output"""
    with open(f"{folder_path}/show_route_table_inet3_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    
    result = ShowRouteTableInet3()
    
    header_match = re.search(r'inet\.3: (\d+) destinations, (\d+) routes \((\d+) active, (\d+) holddown, (\d+) hidden\)', text_content)
    if header_match:
        result.total_destinations = int(header_match.group(1))
        result.total_routes = int(header_match.group(2))
        result.active_routes = int(header_match.group(3))
        result.holddown_routes = int(header_match.group(4))
        result.hidden_routes = int(header_match.group(5))
    
    lines = text_content.split('\n')
    i = 0
    current_entry = None
    
    while i < len(lines):
        line = lines[i]
        
        route_match = re.match(r'^(\S+)\s+\*\[(\S+)/(\d+)\]\s+(.+?),\s+metric\s+(\d+)', line)
        if route_match:
            if current_entry:
                result.entries.append(current_entry)
            
            current_entry = ShowRouteTableInet3Entry(
                destination=route_match.group(1),
                protocol=route_match.group(2),
                preference=route_match.group(3),
                metric=route_match.group(5),
                age=route_match.group(4)
            )
        elif current_entry and line.strip().startswith('>'):
            nexthop_match = re.match(r'^\s+>\s+to\s+(\S+)\s+via\s+(\S+)(?:,\s+Push\s+(\S+))?', line)
            if nexthop_match:
                nexthop = ShowRouteTableInet3NextHop(
                    to=nexthop_match.group(1),
                    via=nexthop_match.group(2),
                    mpls_label=nexthop_match.group(3) if nexthop_match.group(3) else ""
                )
                current_entry.next_hops.append(nexthop)
        elif current_entry and line.strip() and not line.strip().startswith('>'):
            nexthop_match = re.match(r'^\s+to\s+(\S+)\s+via\s+(\S+)(?:,\s+Push\s+(\S+))?', line)
            if nexthop_match:
                nexthop = ShowRouteTableInet3NextHop(
                    to=nexthop_match.group(1),
                    via=nexthop_match.group(2),
                    mpls_label=nexthop_match.group(3) if nexthop_match.group(3) else ""
                )
                current_entry.next_hops.append(nexthop)
        
        i += 1
    
    if current_entry:
        result.entries.append(current_entry)
    
    return asdict(result)

def parse_show_route_table_mpls0(folder_path: str) -> Dict[str, Any]:
    """Parse 'show route table mpls.0 | no-more' output"""
    with open(f"{folder_path}/show_route_table_mpls0_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    
    result = ShowRouteTableMpls0()
    
    header_match = re.search(r'mpls\.0: (\d+) destinations, (\d+) routes \((\d+) active, (\d+) holddown, (\d+) hidden\)', text_content)
    if header_match:
        result.total_destinations = int(header_match.group(1))
        result.total_routes = int(header_match.group(2))
        result.active_routes = int(header_match.group(3))
        result.holddown_routes = int(header_match.group(4))
        result.hidden_routes = int(header_match.group(5))
    
    lines = text_content.split('\n')
    i = 0
    current_entry = None
    
    while i < len(lines):
        line = lines[i]
        
        # Match route entry line
        route_match = re.match(r'^(\d+(?:\(S=\d+\))?)\s+\*\[(\S+)/(\d+)\]\s+(.+?),\s+metric\s+(\d+)', line)
        if route_match:
            if current_entry:
                result.entries.append(current_entry)
            
            current_entry = ShowRouteTableMpls0Entry(
                label=route_match.group(1),
                protocol=route_match.group(2),
                preference=route_match.group(3),
                metric=route_match.group(5),
                age=route_match.group(4)
            )
        elif current_entry:
            # Parse next-hop lines
            # Match "to table X" format
            table_match = re.match(r'^\s+to table\s+(\S+)', line)
            if table_match:
                nexthop = ShowRouteTableMpls0NextHop(
                    action="to table " + table_match.group(1)
                )
                current_entry.next_hops.append(nexthop)
            
            # Match "Receive" action
            elif re.match(r'^\s+Receive', line):
                nexthop = ShowRouteTableMpls0NextHop(action="Receive")
                current_entry.next_hops.append(nexthop)
            
            # Match "via lsi.X (LSP_NAME), Pop" format
            elif 'via lsi.' in line:
                lsi_match = re.match(r'^\s+>\s+via\s+(lsi\.\d+)\s+\(([^)]+)\),\s+(\w+)', line)
                if lsi_match:
                    nexthop = ShowRouteTableMpls0NextHop(
                        via=lsi_match.group(1),
                        lsp_name=lsi_match.group(2),
                        action=lsi_match.group(3)
                    )
                    current_entry.next_hops.append(nexthop)
            
            # Match "via vt-X, Pop" format
            elif 'via vt-' in line:
                vt_match = re.match(r'^\s+>\s+via\s+(vt-[\d/\.]+),\s+(\w+)', line)
                if vt_match:
                    nexthop = ShowRouteTableMpls0NextHop(
                        via=vt_match.group(1),
                        action=vt_match.group(2)
                    )
                    current_entry.next_hops.append(nexthop)
            
            # Match "to X via Y, Swap/Push/Pop" format
            elif line.strip().startswith('>') or line.strip().startswith('to '):
                # Handle active route marker ">"
                is_active = line.strip().startswith('>')
                clean_line = line.strip().lstrip('>')
                
                # Match various next-hop formats
                nh_match = re.match(r'^\s*to\s+(\S+)\s+via\s+(\S+)(?:,\s+(\w+)\s+(\S+))?(?:,\s+label-switched-path\s+(.+))?', clean_line)
                if nh_match:
                    nexthop = ShowRouteTableMpls0NextHop(
                        to=nh_match.group(1),
                        via=nh_match.group(2)
                    )
                    
                    if nh_match.group(5):  # LSP name
                        nexthop.lsp_name = nh_match.group(5)
                    
                    if nh_match.group(3):  # Action like Swap, Push, Pop
                        action = nh_match.group(3)
                        if nh_match.group(4):  # Label value
                            nexthop.action = action
                            nexthop.mpls_label = nh_match.group(4)
                        else:
                            nexthop.action = action
                    
                    current_entry.next_hops.append(nexthop)
        
        i += 1
    
    if current_entry:
        result.entries.append(current_entry)
    
    return asdict(result)




def parse_show_mpls_interface(folder_path: str) -> Dict[str, Any]:

    """Parse 'show mpls interface | no-more' output"""
    with open(f"{folder_path}/show_mpls_interface_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    
    result = ShowMplsInterface()
    
    pattern = r'^(\S+)\s+(Up|Down)\s+(.*)$'
    for match in re.finditer(pattern, text_content, re.MULTILINE):
        if match.group(1) == 'Interface':
            continue
        entry = ShowMplsInterfaceEntry(
            interface=match.group(1),
            state=match.group(2),
            administrative_groups=match.group(3).strip()
        )
        result.entries.append(entry)
    
    return asdict(result)


def parse_show_mpls_lsp(folder_path: str) -> Dict[str, Any]:
    """Parse 'show mpls lsp | no-more' output"""
    with open(f"{folder_path}/show_mpls_lsp_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    
    result = ShowMplsLsp()
    
    sections = re.split(r'\n(Ingress|Egress|Transit) LSP:', text_content)
    
    for i in range(1, len(sections), 2):
        section_type = sections[i]
        section_content = sections[i + 1] if i + 1 < len(sections) else ""
        
        session_match = re.search(r'(\d+)\s+sessions?', section_content)
        total_sessions = int(session_match.group(1)) if session_match else 0
        
        section_obj = ShowMplsLspSection(
            section_type=section_type,
            total_sessions=total_sessions
        )
        
        if section_type == "Ingress":
            pattern = r'^(\S+)\s+(\S+)\s+(Up|Down)\s+(\d+)\s+(\S+)\s+(\S*)\s+(.+)$'
            for match in re.finditer(pattern, section_content, re.MULTILINE):
                entry = ShowMplsLspEntry(
                    to=match.group(1),
                    from_addr=match.group(2),
                    state=match.group(3),
                    rt=match.group(4),
                    p=match.group(5),
                    active_path=match.group(6),
                    lspname=match.group(7).strip()
                )
                section_obj.entries.append(entry)
        else:
            pattern = r'^(\S+)\s+(\S+)\s+(Up|Down)\s+(\d+)\s+(\d+\s+\S+)\s+(\S+)\s+(\S+)\s+(.+)$'
            for match in re.finditer(pattern, section_content, re.MULTILINE):
                entry = ShowMplsLspEntry(
                    to=match.group(1),
                    from_addr=match.group(2),
                    state=match.group(3),
                    rt=match.group(4),
                    p="",
                    active_path="",
                    style=match.group(5).strip(),
                    labelin=match.group(6),
                    labelout=match.group(7),
                    lspname=match.group(8).strip()
                )
                section_obj.entries.append(entry)
        
        totals_match = re.search(r'Total (\d+) displayed, Up (\d+), Down (\d+)', section_content)
        if totals_match:
            section_obj.total_displayed = int(totals_match.group(1))
            section_obj.total_up = int(totals_match.group(2))
            section_obj.total_down = int(totals_match.group(3))
        
        if section_type == "Ingress":
            result.ingress = section_obj
        elif section_type == "Egress":
            result.egress = section_obj
        elif section_type == "Transit":
            result.transit = section_obj
    
    return asdict(result)




def parse_show_mpls_lsp_p2mp(folder_path: str) -> Dict[str, Any]:
    """Parse 'show mpls lsp p2mp | no-more' output"""
    with open(f"{folder_path}/show_mpls_lsp_p2mp_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    
    result = ShowMplsLspP2mp()
    
    sections = re.split(r'\n(Ingress|Egress|Transit) LSP:', text_content)
    
    for i in range(1, len(sections), 2):
        section_type = sections[i]
        section_content = sections[i + 1] if i + 1 < len(sections) else ""
        
        session_match = re.search(r'(\d+)\s+sessions?', section_content)
        total_sessions = int(session_match.group(1)) if session_match else 0
        
        section_obj = ShowMplsLspP2mpSection(
            section_type=section_type,
            total_sessions=total_sessions
        )
        
        p2mp_groups = re.split(r'\nP2MP name: (.+?), P2MP branch count: (\d+)', section_content)
        
        for j in range(1, len(p2mp_groups), 3):
            p2mp_name = p2mp_groups[j]
            branch_count = int(p2mp_groups[j + 1])
            group_content = p2mp_groups[j + 2] if j + 2 < len(p2mp_groups) else ""
            
            group = ShowMplsLspP2mpGroup(
                p2mp_name=p2mp_name,
                branch_count=branch_count
            )
            
            if section_type == "Ingress":
                pattern = r'^(\S+)\s+(\S+)\s+(Up|Down)\s+(\d+)\s+(\S+)\s+(.+)$'
                for match in re.finditer(pattern, group_content, re.MULTILINE):
                    entry = ShowMplsLspP2mpEntry(
                        to=match.group(1),
                        from_addr=match.group(2),
                        state=match.group(3),
                        rt=match.group(4),
                        p=match.group(5),
                        lspname=match.group(6).strip()
                    )
                    group.entries.append(entry)
            else:
                pattern = r'^(\S+)\s+(\S+)\s+(Up|Down)\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(.+)$'
                for match in re.finditer(pattern, group_content, re.MULTILINE):
                    entry = ShowMplsLspP2mpEntry(
                        to=match.group(1),
                        from_addr=match.group(2),
                        state=match.group(3),
                        rt=match.group(4),
                        style=match.group(5),
                        labelin=match.group(6),
                        labelout=match.group(7),
                        lspname=match.group(8).strip()
                    )
                    group.entries.append(entry)
            
            section_obj.groups.append(group)
        
        totals_match = re.search(r'Total (\d+) displayed, Up (\d+), Down (\d+)', section_content)
        if totals_match:
            section_obj.total_displayed = int(totals_match.group(1))
            section_obj.total_up = int(totals_match.group(2))
            section_obj.total_down = int(totals_match.group(3))
        
        if section_type == "Ingress":
            result.ingress = section_obj
        elif section_type == "Egress":
            result.egress = section_obj
        elif section_type == "Transit":
            result.transit = section_obj
    
    return asdict(result)


def parse_show_bgp_summary(folder_path: str) -> Dict[str, Any]:
    """Parse 'show bgp summary | no-more' output"""
    with open(f"{folder_path}/show_bgp_summary_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    
    result = ShowBgpSummary()
    
    threading_match = re.search(r'Threading mode:\s+(.+)', text_content)
    if threading_match:
        result.threading_mode = threading_match.group(1)
    
    ebgp_match = re.search(r'Default eBGP mode:\s+(.+)', text_content)
    if ebgp_match:
        result.default_ebgp_mode = ebgp_match.group(1)
    
    groups_match = re.search(r'Groups:\s+(\d+)\s+Peers:\s+(\d+)\s+Down peers:\s+(\d+)', text_content)
    if groups_match:
        result.groups = int(groups_match.group(1))
        result.peers = int(groups_match.group(2))
        result.down_peers = int(groups_match.group(3))
    
    table_pattern = r'^(\S+(?:\.\S+)?)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)$'
    for match in re.finditer(table_pattern, text_content, re.MULTILINE):
        table = ShowBgpSummaryTable(
            table_name=match.group(1),
            total_paths=int(match.group(2)),
            active_paths=int(match.group(3)),
            suppressed=int(match.group(4)),
            history=int(match.group(5)),
            damp_state=int(match.group(6)),
            pending=int(match.group(7))
        )
        result.tables.append(table)
    
    peer_pattern = r'^(\d+\.\d+\.\d+\.\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\S+(?:\s+\S+)*?)\s+(Active|Establ\w*|Connect|Idle)'
    
    for match in re.finditer(peer_pattern, text_content, re.MULTILINE):
        peer = ShowBgpSummaryPeer(
            peer=match.group(1),
            asn=match.group(2),
            in_pkt=match.group(3),
            out_pkt=match.group(4),
            out_q=match.group(5),
            flaps=match.group(6),
            last_up_dwn=match.group(7),
            state=match.group(8)
        )
        
        peer_pos = match.end()
        remaining_text = text_content[peer_pos:]
        
        rib_pattern = r'^\s+(\S+(?:\.\S+)?):\s+(.+)$'
        for rib_match in re.finditer(rib_pattern, remaining_text, re.MULTILINE):
            if rib_match.start() > remaining_text.find('\n' + str(match.group(1)[0])) and remaining_text.find('\n' + str(match.group(1)[0])) != -1:
                break
            
            rib = ShowBgpSummaryPeerRib(
                table_name=rib_match.group(1),
                active_received_accepted_damped=rib_match.group(2)
            )
            peer.ribs.append(rib)
        
        result.peer_list.append(peer)
    
    return asdict(result)

def parse_show_bgp_neighbor(folder_path: str) -> Dict[str, Any]:
    """Parse 'show bgp neighbor | no-more' output"""
    with open(f"{folder_path}/show_bgp_neighbor_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    
    result = ShowBgpNeighbor()
    
    peer_sections = re.split(r'\nPeer:\s+', text_content)
    
    for section in peer_sections[1:]:
        neighbor = ShowBgpNeighborEntry(peer="", peer_as="", local="", local_as="")
        
        peer_match = re.match(r'(\S+)\s+AS\s+(\d+)\s+Local:\s+(\S+)\s+AS\s+(\d+)', section)
        if peer_match:
            neighbor.peer = peer_match.group(1)
            neighbor.peer_as = peer_match.group(2)
            neighbor.local = peer_match.group(3)
            neighbor.local_as = peer_match.group(4)
        
        neighbor.tables = []
        table_pattern = r'Table\s+(\S+)\s+Bit:\s+(\w+)\s+(.*?)(?=Table\s+\S+\s+Bit:|Last traffic|$)'
        
        for table_match in re.finditer(table_pattern, section, re.DOTALL):
            table = ShowBgpNeighborTable(table_name=table_match.group(1))
            table.bit = table_match.group(2)
            table_content = table_match.group(3)
            
            rib_states = re.findall(r'RIB State:\s+(.+)', table_content)
            table.rib_state = rib_states
            
            send_state_match = re.search(r'Send state:\s+(.+)', table_content)
            if send_state_match:
                table.send_state = send_state_match.group(1)
            
            active_match = re.search(r'Active prefixes:\s+(\d+)', table_content)
            if active_match:
                table.active_prefixes = int(active_match.group(1))
            
            received_match = re.search(r'Received prefixes:\s+(\d+)', table_content)
            if received_match:
                table.received_prefixes = int(received_match.group(1))
            
            accepted_match = re.search(r'Accepted prefixes:\s+(\d+)', table_content)
            if accepted_match:
                table.accepted_prefixes = int(accepted_match.group(1))
            
            suppressed_match = re.search(r'Suppressed due to damping:\s+(\d+)', table_content)
            if suppressed_match:
                table.suppressed_damping = int(suppressed_match.group(1))
            
            advertised_match = re.search(r'Advertised prefixes:\s+(\d+)', table_content)
            if advertised_match:
                table.advertised_prefixes = int(advertised_match.group(1))
            
            neighbor.tables.append(table)
        
        result.neighbors.append(neighbor)
    
    return asdict(result)




def parse_show_isis_adjacency_extensive(folder_path: str) -> Dict[str, Any]:
    """Parse 'show isis adjacency extensive | no-more' output"""
    with open(f"{folder_path}/show_isis_adjacency_extensive_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    result = ShowIsisAdjacencyExtensive()
    
    adjacency_sections = re.split(r'\n(?=[A-Z0-9]+\n\s+Interface:)', text_content)
    
    for section in adjacency_sections:
        if not section.strip():
            continue
        
        system_match = re.match(r'^([A-Z0-9]+)', section)
        if not system_match:
            continue
        
        entry = ShowIsisAdjacencyEntry(
            system_name=system_match.group(1),
            interface="",
            level="",
            state="",
            expires_in="",
            priority="",
            up_down_transitions=0,
            last_transition="",
            circuit_type="",
            speaks="",
            topologies="",
            restart_capable="",
            adjacency_advertisement=""
        )
        
        interface_match = re.search(r'Interface:\s+(\S+)', section)
        if interface_match:
            entry.interface = interface_match.group(1)
        
        level_match = re.search(r'Level:\s+(\d+)', section)
        if level_match:
            entry.level = level_match.group(1)
        
        state_match = re.search(r'State:\s+(\w+)', section)
        if state_match:
            entry.state = state_match.group(1)
        
        expires_match = re.search(r'Expires in\s+(\d+\s+secs)', section)
        if expires_match:
            entry.expires_in = expires_match.group(1)
        
        priority_match = re.search(r'Priority:\s+(\d+)', section)
        if priority_match:
            entry.priority = priority_match.group(1)
        
        transitions_match = re.search(r'Up/Down transitions:\s+(\d+)', section)
        if transitions_match:
            entry.up_down_transitions = int(transitions_match.group(1))
        
        last_trans_match = re.search(r'Last transition:\s+(.+?)(?:\n|$)', section)
        if last_trans_match:
            entry.last_transition = last_trans_match.group(1)
        
        circuit_type_match = re.search(r'Circuit type:\s+(\d+)', section)
        if circuit_type_match:
            entry.circuit_type = circuit_type_match.group(1)
        
        speaks_match = re.search(r'Speaks:\s+(.+?)(?:,|\n)', section)
        if speaks_match:
            entry.speaks = speaks_match.group(1).strip()
        
        topologies_match = re.search(r'Topologies:\s+(.+)', section)
        if topologies_match:
            entry.topologies = topologies_match.group(1).strip()
        
        restart_match = re.search(r'Restart capable:\s+(\w+)', section)
        if restart_match:
            entry.restart_capable = restart_match.group(1)
        
        adj_adv_match = re.search(r'Adjacency advertisement:\s+(.+)', section)
        if adj_adv_match:
            entry.adjacency_advertisement = adj_adv_match.group(1).strip()
        
        ip_match = re.search(r'IP addresses:\s+(.+)', section)
        if ip_match:
            entry.ip_addresses = [ip_match.group(1).strip()]
        
        result.entries.append(entry)
    
    return asdict(result)



def parse_show_route_table_inet0(folder_path: str) -> Dict[str, Any]:
    """Parse 'show route table inet.0 | no-more' output"""
    with open(f"{folder_path}/show_route_table_inet0_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    
    result = ShowRouteTableInet0()
    
    header_match = re.search(r'inet\.0: (\d+) destinations, (\d+) routes \((\d+) active, (\d+) holddown, (\d+) hidden\)', text_content)
    if header_match:
        result.total_destinations = int(header_match.group(1))
        result.total_routes = int(header_match.group(2))
        result.active_routes = int(header_match.group(3))
        result.holddown_routes = int(header_match.group(4))
        result.hidden_routes = int(header_match.group(5))
    
    lines = text_content.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i]
        
        route_match = re.match(r'^(\S+)\s+\*\[(\S+)/(\d+)\]\s+(.+?),\s+metric\s+(\d+)', line)
        if route_match:
            destination = route_match.group(1)
            protocol = route_match.group(2)
            preference = route_match.group(3)
            age = route_match.group(4)
            metric = route_match.group(5)
            
            i += 1
            if i < len(lines):
                nexthop_match = re.match(r'^\s+>\s+to\s+(\S+)\s+via\s+(\S+)(?:,\s+Push\s+(\S+))?', lines[i])
                if nexthop_match:
                    entry = ShowRouteTableInet0Entry(
                        destination=destination,
                        protocol=protocol,
                        preference=preference,
                        metric=metric,
                        age=age,
                        next_hop=nexthop_match.group(1),
                        via=nexthop_match.group(2),
                        mpls_label=nexthop_match.group(3) if nexthop_match.group(3) else ""
                    )
                    result.entries.append(entry)
        
        i += 1
    
    return asdict(result)




def parse_show_route_summary(folder_path: str) -> Dict[str, Any]:
    """Parse 'show route summary | no-more' output"""
    with open(f"{folder_path}/show_route_summary_no-more.txt", 'r') as f:
        text_content = f.read()
    #print(text_content)
    
    result = ShowRouteSummary()
    
    as_match = re.search(r'Autonomous system number:\s+(\d+)', text_content)
    if as_match:
        result.autonomous_system = as_match.group(1)
    
    router_id_match = re.search(r'Router ID:\s+(\S+)', text_content)
    if router_id_match:
        result.router_id = router_id_match.group(1)
    
    highwater = ShowRouteSummaryHighwater()
    hw_match = re.search(r'RIB unique destination routes:\s+(.+)', text_content)
    if hw_match:
        highwater.rib_unique_destination_routes = hw_match.group(1).strip()
    
    hw_routes_match = re.search(r'RIB routes\s+:\s+(.+)', text_content)
    if hw_routes_match:
        highwater.rib_routes = hw_routes_match.group(1).strip()
    
    hw_fib_match = re.search(r'FIB routes\s+:\s+(.+)', text_content)
    if hw_fib_match:
        highwater.fib_routes = hw_fib_match.group(1).strip()
    
    hw_vrf_match = re.search(r'VRF type routing instances\s+:\s+(.+)', text_content)
    if hw_vrf_match:
        highwater.vrf_type_routing_instances = hw_vrf_match.group(1).strip()
    
    result.highwater = highwater
    
    table_pattern = r'^(\S+(?:\.\S+)?): (\d+) destinations, (\d+) routes \((\d+) active, (\d+) holddown, (\d+) hidden\)'
    
    tables_section = text_content.split('Highwater Mark')[1] if 'Highwater Mark' in text_content else text_content
    
    current_table = None
    for line in tables_section.split('\n'):
        table_match = re.match(table_pattern, line.strip())
        if table_match:
            current_table = ShowRouteSummaryTable(
                table_name=table_match.group(1),
                destinations=int(table_match.group(2)),
                routes=int(table_match.group(3)),
                active=int(table_match.group(4)),
                holddown=int(table_match.group(5)),
                hidden=int(table_match.group(6))
            )
            result.tables.append(current_table)
        elif current_table and line.strip():
            protocol_match = re.match(r'^\s+(\S+):\s+(\d+) routes?,\s+(\d+) active', line.strip())
            if protocol_match:
                protocol = ShowRouteSummaryProtocol(
                    protocol=protocol_match.group(1),
                    routes=int(protocol_match.group(2)),
                    active=int(protocol_match.group(3))
                )
                current_table.protocols.append(protocol)
    
    return asdict(result)


def save_all_to_json(results: Dict[str, Any], folder_path: str):
    """Collects all parsed results and saves to JSON file with nice preview"""
    check_type = 'pre_check' if 'pre_check' in folder_path else 'post_check'
    filename = f"{check_type}.json"
    
    # Preview before saving
    print("\n" + "="*80)
    print(f"PREPARING TO SAVE {len(results)} PARSED COMMANDS TO: {filename}")
    print("Commands included:")
    for cmd, data in results.items():
        entry_count = len(data.get('entries', [])) if isinstance(data, dict) and 'entries' in data else "N/A"
        print(f"  • {cmd:32} → {entry_count} entries")
    print("="*80 + "\n")
    
    # Load existing if exists
    existing_data = {}
    if os.path.exists(filename):
        try:
            with open(filename, 'r') as f:
                existing_data = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            pass
    
    # Update with new results
    existing_data.update(results)
    
    # Save to file
    with open(filename, 'w') as f:
        json.dump(existing_data, f, indent=2)
    
    print(f"Done! Results saved to:\n → {os.path.abspath(filename)}\n")

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python mx_parser.py <folder_path>")
        sys.exit(1)

    folder_path = sys.argv[1]
    print(f"\nStarting parsing from folder: {folder_path}\n")

    results = {}

    # results["show_arp_no_resolve"] = parse_show_arp_no_resolve(folder_path)
    # results["show_vrrp_summary"] = parse_show_vrrp_summary(folder_path)
    # results["show_lldp_neighbors"] = parse_show_lldp_neighbors(folder_path)
    # results["show_bfd_session"] = parse_show_bfd_session(folder_path)


    # results["show_rsvp_neighbor"] = parse_show_rsvp_neighbor(folder_path)
    # results["show_rsvp_session"] = parse_show_rsvp_session(folder_path)

    # results["show_route_table_inet3"] = parse_show_route_table_inet3(folder_path)
    # results["show_route_table_mpls0"] = parse_show_route_table_mpls0(folder_path)

    # results["show_mpls_interface"] = parse_show_mpls_interface(folder_path)
    # results["show_mpls_lsp"] = parse_show_mpls_lsp(folder_path)
    # results["show_mpls_lsp_p2mp"] = parse_show_mpls_lsp_p2mp(folder_path)

    # results["show_bgp_summary"] = parse_show_bgp_summary(folder_path)
    # results["show_bgp_neighbor"] = parse_show_bgp_neighbor(folder_path)

    # results["show_isis_adjacency_extensive"] = parse_show_isis_adjacency_extensive(folder_path)
    # results["show_route_summary"] = parse_show_route_summary(folder_path)

    save_all_to_json(results, folder_path)
