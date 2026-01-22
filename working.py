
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

