import re
import json
import os
import sys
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
from total_parser import save_all_to_json
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any
import re






def parse_show_rsvp_neighbor(folder_path: str) -> Dict[str, Any]:
    """Parse show rsvp neighbor no more output"""
    try:
        with open(f"{folder_path}/show_rsvp_neighbor_no-more.txt", "r") as f:
            text_content = f.read()
        
        print(text_content, "\n")
        result = ShowRsvpNeighbor()

        # Extract total neighbors
        total_match = re.search(r"RSVP neighbor:\s+(\d+)\s+learned", text_content)
        if total_match:
            result.total_neighbors = int(total_match.group(1))

        # Updated pattern - LastChange has TWO fields: date and time
        # Format: IP Idle Up/Dn LastChangeDate LastChangeTime HelloInt HelloTx/Rx MsgRcvd
        pattern = r"(\d+\.\d+\.\d+\.\d+)\s+(\d+)\s+(\d+/\d+)\s+(\S+)\s+(\S+)\s+(\d+)\s+(\d+/\d+)\s+(\d+)"

        for match in re.finditer(pattern, text_content, re.MULTILINE):
            entry = ShowRsvpNeighborEntry(
                address=match.group(1),
                idle=int(match.group(2)),
                up_dn=match.group(3),
                last_change=f"{match.group(4)} {match.group(5)}",  # Combine date and time
                hello_interval=int(match.group(6)),
                hello_tx_rx=match.group(7),
                msg_rcvd=int(match.group(8))
            )
            result.entries.append(entry)
        
        result_dict = asdict(result)
        print(result_dict)
        return result_dict
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_rsvp_neighbor_no-more.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}

def parse_show_mpls_interface(folder_path: str) -> Dict[str, Any]:

    """Parse 'show mpls interface | no-more' output"""
    with open(f"{folder_path}/show_mpls_interface_no-more.txt", 'r') as f:
        text_content = f.read()
    print(text_content,"\n","\n")
    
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
    
    r=asdict(result)
    print(r)
    return r



def parse_show_isis_adjacency_extensive(folder_path: str) -> Dict[str, Any]:
    """Parse 'show isis adjacency extensive | no-more' output"""
    with open(f"{folder_path}/show_isis_adjacency_extensive_no-more.txt", 'r') as f:
        text_content = f.read()
    print(text_content,"\n","\n")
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
        
        # Fixed: Remove trailing comma from interface
        interface_match = re.search(r'Interface:\s+(\S+),', section)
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
        
        # Fixed: Capture both IP and IPv6
        speaks_match = re.search(r'Speaks:\s+(.+?)(?:\n)', section)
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
        
        # NEW: Parse Adj-SID entries
        adj_sid_pattern = r'Level\s+(\d+)\s+(IPv[46])\s+(\w+)\s+Adj-SID:\s+(\d+),\s+Flags:\s+(.+)'
        for adj_match in re.finditer(adj_sid_pattern, section):
            adj_sid = {
                'level': adj_match.group(1),
                'ip_version': adj_match.group(2),
                'protection': adj_match.group(3),
                'sid': adj_match.group(4),
                'flags': adj_match.group(5).strip()
            }
            entry.adj_sids.append(adj_sid)
        
        # NEW: Parse Transition log
        transition_log_match = re.search(r'Transition log:\s*\n\s+When\s+State\s+Event\s+Down reason\s*\n((?:\s+\S.*\n?)+)', section)
        if transition_log_match:
            log_text = transition_log_match.group(1)
            transition_pattern = r'(\w{3}\s+\w{3}\s+\d+\s+\d+:\d+:\d+)\s+(\w+)\s+(.+?)(?:\s{2,}(.+))?$'
            for trans_match in re.finditer(transition_pattern, log_text, re.MULTILINE):
                transition = {
                    'when': trans_match.group(1),
                    'state': trans_match.group(2),
                    'event': trans_match.group(3).strip(),
                    'down_reason': trans_match.group(4).strip() if trans_match.group(4) else ''
                }
                entry.transition_log.append(transition)
        
        result.entries.append(entry)
    
    r = asdict(result)
    print(r)
    return r
def parse_show_route_summary(folder_path: str) -> Dict[str, Any]:
    """Parse 'show route summary | no-more' output"""
    with open(f"{folder_path}/show_route_summary_no-more.txt", 'r') as f:
        text_content = f.read()
    print(text_content,"\n","\n")
    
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
    
    # Pattern to match table headers
    table_pattern = r'^(\S+(?:\.\S+)?): (\d+) destinations, (\d+) routes \((\d+) active, (\d+) holddown, (\d+) hidden\)'
    # Pattern to match protocol lines - FIXED: removed '?' after 'routes' to make it required
    protocol_pattern = r'^\s+(\S+):\s+(\d+) routes,\s+(\d+) active'
    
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
        elif current_table:
            # Check protocol line - don't strip() before matching to preserve leading whitespace
            protocol_match = re.match(protocol_pattern, line)
            if protocol_match:
                protocol = ShowRouteSummaryProtocol(
                    protocol=protocol_match.group(1),
                    routes=int(protocol_match.group(2)),
                    active=int(protocol_match.group(3))
                )
                current_table.protocols.append(protocol)
    
    r = asdict(result)
    print(r)
    return r



if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python mx_parser.py <folder_path>")
        sys.exit(1)

    folder_path = sys.argv[1]
    # print(f"\nStarting parsing from folder: {folder_path}\n")

    results = {}

    # results["show_arp_no_resolve"] = parse_show_rsvp_neighbor(folder_path)
    results["parse_show_route_summary"] = parse_show_route_summary(folder_path)
    
    # print(results)