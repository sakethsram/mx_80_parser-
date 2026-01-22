from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any
import re
import sys

# MPLS LSP dataclasses
@dataclass
class MplsLspIngressEntry:
    to: str
    from_: str
    state: str
    rt: int
    p: str
    active_path: str
    lsp_name: str

@dataclass
class MplsLspEgressEntry:
    to: str
    from_: str
    state: str
    rt: int
    style: str
    label_in: str
    label_out: str
    lsp_name: str

@dataclass
class MplsLspTransitEntry:
    to: str
    from_: str
    state: str
    rt: int
    style: str
    label_in: str
    label_out: str
    lsp_name: str

@dataclass
class ShowMplsLsp:
    ingress_sessions: int = 0
    ingress_up: int = 0
    ingress_down: int = 0
    ingress_entries: List[MplsLspIngressEntry] = field(default_factory=list)
    egress_sessions: int = 0
    egress_up: int = 0
    egress_down: int = 0
    egress_entries: List[MplsLspEgressEntry] = field(default_factory=list)
    transit_sessions: int = 0
    transit_up: int = 0
    transit_down: int = 0
    transit_entries: List[MplsLspTransitEntry] = field(default_factory=list)

# MPLS LSP P2MP dataclasses
@dataclass
class MplsLspP2mpIngressEntry:
    to: str
    from_: str
    state: str
    rt: int
    p: str
    active_path: str
    lsp_name: str

@dataclass
class MplsLspP2mpIngressGroup:
    p2mp_name: str
    branch_count: int
    entries: List[MplsLspP2mpIngressEntry] = field(default_factory=list)

@dataclass
class MplsLspP2mpEgressEntry:
    to: str
    from_: str
    state: str
    rt: int
    style: str
    label_in: str
    label_out: str
    lsp_name: str

@dataclass
class MplsLspP2mpEgressGroup:
    p2mp_name: str
    branch_count: int
    entries: List[MplsLspP2mpEgressEntry] = field(default_factory=list)

@dataclass
class MplsLspP2mpTransitEntry:
    to: str
    from_: str
    state: str
    rt: int
    style: str
    label_in: str
    label_out: str
    lsp_name: str

@dataclass
class MplsLspP2mpTransitGroup:
    p2mp_name: str
    branch_count: int
    entries: List[MplsLspP2mpTransitEntry] = field(default_factory=list)

@dataclass
class ShowMplsLspP2mp:
    ingress_sessions: int = 0
    ingress_up: int = 0
    ingress_down: int = 0
    ingress_groups: List[MplsLspP2mpIngressGroup] = field(default_factory=list)
    egress_sessions: int = 0
    egress_up: int = 0
    egress_down: int = 0
    egress_groups: List[MplsLspP2mpEgressGroup] = field(default_factory=list)
    transit_sessions: int = 0
    transit_up: int = 0
    transit_down: int = 0
    transit_groups: List[MplsLspP2mpTransitGroup] = field(default_factory=list)

# RSVP dataclasses
@dataclass
class RsvpSessionEntry:
    to_address: str
    from_address: str
    state: str
    rt: int
    style: str
    label_in: str
    label_out: str
    lsp_name: str

@dataclass
class RsvpSection:
    section_type: str
    total_sessions: int
    sessions_up: int
    sessions_down: int
    entries: List[RsvpSessionEntry] = field(default_factory=list)

@dataclass
class ShowRsvpData:
    ingress: RsvpSection = None
    egress: RsvpSection = None
    transit: RsvpSection = None

# RSVP Session dataclasses
@dataclass
class RsvpSessionSection:
    section_type: str
    total_sessions: int
    sessions_displayed: int
    sessions_up: int
    sessions_down: int
    entries: List[RsvpSessionEntry] = field(default_factory=list)

@dataclass
class ShowRsvpSessionData:
    ingress: RsvpSessionSection = None
    egress: RsvpSessionSection = None
    transit: RsvpSessionSection = None

# MPLS LSP Unidirectional dataclasses
@dataclass
class MplsLspEntry:
    to_address: str
    from_address: str
    state: str
    rt: int
    style: str
    label_in: str
    label_out: str
    lsp_name: str

@dataclass
class MplsLspSection:
    section_type: str
    total_sessions: int
    sessions_displayed: int
    sessions_up: int
    sessions_down: int
    entries: List[MplsLspEntry] = field(default_factory=list)

@dataclass
class ShowMplsLspData:
    ingress: MplsLspSection = None
    egress: MplsLspSection = None
    transit: MplsLspSection = None

# Route Table dataclasses
@dataclass
class RouteEntry:
    destination: str
    protocol: str
    preference: int
    metric: int
    age: str
    next_hop: str
    interface: str
    flags: str = ""

@dataclass
class RouteTableData:
    table_name: str
    total_destinations: int
    total_routes: int
    active_routes: int
    holddown_routes: int
    hidden_routes: int
    entries: List[RouteEntry] = field(default_factory=list)



def parse_show_mpls_lsp(folder_path: str) -> Dict[str, Any]:
    """Parse 'show mpls lsp | no-more' output"""
    try:
        with open(f"{folder_path}/show_mpls_lsp_no-more.txt", "r") as f:
            text_content = f.read()
        
        print(text_content, "\n")
        result = ShowMplsLsp()
        
        # Parse Ingress LSP section
        ingress_header = re.search(r'Ingress LSP:\s+(\d+)\s+sessions', text_content)
        if ingress_header:
            result.ingress_sessions = int(ingress_header.group(1))
        
        ingress_total = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', 
                                  text_content.split('Egress LSP:')[0] if 'Egress LSP:' in text_content else text_content)
        if ingress_total:
            result.ingress_up = int(ingress_total.group(2))
            result.ingress_down = int(ingress_total.group(3))
        
        # Pattern for Ingress entries
        ingress_pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(\w+)\s+(\d+)\s+(\*|\s)\s+(\S*)\s+(.+)'
        
        # Extract ingress section
        if 'Ingress LSP:' in text_content and 'Egress LSP:' in text_content:
            ingress_section = text_content.split('Ingress LSP:')[1].split('Egress LSP:')[0]
            for match in re.finditer(ingress_pattern, ingress_section, re.MULTILINE):
                entry = MplsLspIngressEntry(
                    to=match.group(1),
                    from_=match.group(2),
                    state=match.group(3),
                    rt=int(match.group(4)),
                    p=match.group(5).strip(),
                    active_path=match.group(6).strip(),
                    lsp_name=match.group(7).strip()
                )
                result.ingress_entries.append(entry)
        
        # Parse Egress LSP section
        egress_header = re.search(r'Egress LSP:\s+(\d+)\s+sessions', text_content)
        if egress_header:
            result.egress_sessions = int(egress_header.group(1))
        
        if 'Egress LSP:' in text_content:
            egress_section_text = text_content.split('Egress LSP:')[1]
            egress_total = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', 
                                     egress_section_text.split('Transit LSP:')[0] if 'Transit LSP:' in egress_section_text else egress_section_text)
            if egress_total:
                result.egress_up = int(egress_total.group(2))
                result.egress_down = int(egress_total.group(3))
        
        # Pattern for Egress entries
        egress_pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(\w+)\s+(\d+)\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(.+)'
        
        # Extract egress section
        if 'Egress LSP:' in text_content:
            egress_section = text_content.split('Egress LSP:')[1]
            if 'Transit LSP:' in egress_section:
                egress_section = egress_section.split('Transit LSP:')[0]
            
            for match in re.finditer(egress_pattern, egress_section, re.MULTILINE):
                entry = MplsLspEgressEntry(
                    to=match.group(1),
                    from_=match.group(2),
                    state=match.group(3),
                    rt=int(match.group(4)),
                    style=f"{match.group(5)} {match.group(6)}",
                    label_in=match.group(7),
                    label_out=match.group(8),
                    lsp_name=match.group(9).strip()
                )
                result.egress_entries.append(entry)
        
        # Parse Transit LSP section
        transit_header = re.search(r'Transit LSP:\s+(\d+)\s+sessions', text_content)
        if transit_header:
            result.transit_sessions = int(transit_header.group(1))
        
        if 'Transit LSP:' in text_content:
            transit_section_text = text_content.split('Transit LSP:')[1]
            transit_total = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', transit_section_text)
            if transit_total:
                result.transit_up = int(transit_total.group(2))
                result.transit_down = int(transit_total.group(3))
        
        # Pattern for Transit entries (same as Egress)
        transit_pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(\w+)\s+(\d+)\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(.+)'
        
        # Extract transit section
        if 'Transit LSP:' in text_content:
            transit_section = text_content.split('Transit LSP:')[1]
            
            for match in re.finditer(transit_pattern, transit_section, re.MULTILINE):
                entry = MplsLspTransitEntry(
                    to=match.group(1),
                    from_=match.group(2),
                    state=match.group(3),
                    rt=int(match.group(4)),
                    style=f"{match.group(5)} {match.group(6)}",
                    label_in=match.group(7),
                    label_out=match.group(8),
                    lsp_name=match.group(9).strip()
                )
                result.transit_entries.append(entry)
        
        result_dict = asdict(result)
        print(result_dict)
        return result_dict
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_mpls_lsp_no-more.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}
def parse_show_mpls_lsp_p2mp(folder_path: str) -> Dict[str, Any]:
    """Parse 'show mpls lsp p2mp | no-more' output"""
    try:
        with open(f"{folder_path}/show_mpls_lsp_p2mp_no-more.txt", "r") as f:
            text_content = f.read()
        
        print(text_content, "\n")
        result = ShowMplsLspP2mp()
        
        # Parse Ingress LSP section
        ingress_header = re.search(r'Ingress LSP:\s+(\d+)\s+sessions', text_content)
        if ingress_header:
            result.ingress_sessions = int(ingress_header.group(1))
        
        ingress_total = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', 
                                  text_content.split('Egress LSP:')[0] if 'Egress LSP:' in text_content else text_content)
        if ingress_total:
            result.ingress_up = int(ingress_total.group(2))
            result.ingress_down = int(ingress_total.group(3))
        
        # Extract ingress section
        if 'Ingress LSP:' in text_content and 'Egress LSP:' in text_content:
            ingress_section = text_content.split('Ingress LSP:')[1].split('Egress LSP:')[0]
            
            # Split by P2MP name
            p2mp_blocks = re.split(r'(?=P2MP name:)', ingress_section)
            
            for block in p2mp_blocks:
                if not block.strip():
                    continue
                
                # Parse P2MP header
                p2mp_match = re.search(r'P2MP name:\s+(.+?),\s+P2MP branch count:\s+(\d+)', block)
                if not p2mp_match:
                    continue
                
                group = MplsLspP2mpIngressGroup(
                    p2mp_name=p2mp_match.group(1),
                    branch_count=int(p2mp_match.group(2))
                )
                
                # Parse entries within this P2MP group
                ingress_pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(\w+)\s+(\d+)\s+(\*|\s)\s+(\S*)\s+(.+)'
                for match in re.finditer(ingress_pattern, block, re.MULTILINE):
                    entry = MplsLspP2mpIngressEntry(
                        to=match.group(1),
                        from_=match.group(2),
                        state=match.group(3),
                        rt=int(match.group(4)),
                        p=match.group(5).strip(),
                        active_path=match.group(6).strip(),
                        lsp_name=match.group(7).strip()
                    )
                    group.entries.append(entry)
                
                result.ingress_groups.append(group)
        
        # Parse Egress LSP section
        egress_header = re.search(r'Egress LSP:\s+(\d+)\s+sessions', text_content)
        if egress_header:
            result.egress_sessions = int(egress_header.group(1))
        
        if 'Egress LSP:' in text_content:
            egress_section_text = text_content.split('Egress LSP:')[1]
            egress_total = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', 
                                     egress_section_text.split('Transit LSP:')[0] if 'Transit LSP:' in egress_section_text else egress_section_text)
            if egress_total:
                result.egress_up = int(egress_total.group(2))
                result.egress_down = int(egress_total.group(3))
        
        # Extract egress section
        if 'Egress LSP:' in text_content:
            egress_section = text_content.split('Egress LSP:')[1]
            if 'Transit LSP:' in egress_section:
                egress_section = egress_section.split('Transit LSP:')[0]
            
            # Split by P2MP name
            p2mp_blocks = re.split(r'(?=P2MP name:)', egress_section)
            
            for block in p2mp_blocks:
                if not block.strip():
                    continue
                
                # Parse P2MP header
                p2mp_match = re.search(r'P2MP name:\s+(.+?),\s+P2MP branch count:\s+(\d+)', block)
                if not p2mp_match:
                    continue
                
                group = MplsLspP2mpEgressGroup(
                    p2mp_name=p2mp_match.group(1),
                    branch_count=int(p2mp_match.group(2))
                )
                
                # Parse entries within this P2MP group
                egress_pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(\w+)\s+(\d+)\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(.+)'
                for match in re.finditer(egress_pattern, block, re.MULTILINE):
                    entry = MplsLspP2mpEgressEntry(
                        to=match.group(1),
                        from_=match.group(2),
                        state=match.group(3),
                        rt=int(match.group(4)),
                        style=f"{match.group(5)} {match.group(6)}",
                        label_in=match.group(7),
                        label_out=match.group(8),
                        lsp_name=match.group(9).strip()
                    )
                    group.entries.append(entry)
                
                result.egress_groups.append(group)
        
        # Parse Transit LSP section
        transit_header = re.search(r'Transit LSP:\s+(\d+)\s+sessions', text_content)
        if transit_header:
            result.transit_sessions = int(transit_header.group(1))
        
        if 'Transit LSP:' in text_content:
            transit_section_text = text_content.split('Transit LSP:')[1]
            transit_total = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', transit_section_text)
            if transit_total:
                result.transit_up = int(transit_total.group(2))
                result.transit_down = int(transit_total.group(3))
        
        # Extract transit section
        if 'Transit LSP:' in text_content:
            transit_section = text_content.split('Transit LSP:')[1]
            
            # Split by P2MP name
            p2mp_blocks = re.split(r'(?=P2MP name:)', transit_section)
            
            for block in p2mp_blocks:
                if not block.strip():
                    continue
                
                # Parse P2MP header
                p2mp_match = re.search(r'P2MP name:\s+(.+?),\s+P2MP branch count:\s+(\d+)', block)
                if not p2mp_match:
                    continue
                
                group = MplsLspP2mpTransitGroup(
                    p2mp_name=p2mp_match.group(1),
                    branch_count=int(p2mp_match.group(2))
                )
                
                # Parse entries within this P2MP group
                transit_pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(\w+)\s+(\d+)\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(.+)'
                for match in re.finditer(transit_pattern, block, re.MULTILINE):
                    entry = MplsLspP2mpTransitEntry(
                        to=match.group(1),
                        from_=match.group(2),
                        state=match.group(3),
                        rt=int(match.group(4)),
                        style=f"{match.group(5)} {match.group(6)}",
                        label_in=match.group(7),
                        label_out=match.group(8),
                        lsp_name=match.group(9).strip()
                    )
                    group.entries.append(entry)
                
                result.transit_groups.append(group)
        
        result_dict = asdict(result)
        print(result_dict)
        return result_dict
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_mpls_lsp_p2mp_no-more.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}
def parse_show_rsvp_neighbor_no_more(folder_path: str) -> Dict[str, Any]:
    """Parse show rsvp neighbor no more output"""
    try:
        with open(f"{folder_path}/show_rsvp_neighbor_no-more.txt", "r") as f:
            text_content = f.read()
        
        print(text_content, "\n")
        
        result = ShowRsvpData()
        
        # Split by sections (Ingress, Egress, Transit)
        sections = re.split(r'(Ingress RSVP:|Egress RSVP:|Transit RSVP:)', text_content)
        
        for i in range(1, len(sections), 2):
            section_header = sections[i].strip()
            section_content = sections[i + 1] if i + 1 < len(sections) else ""
            
            # Determine section type
            if "Ingress" in section_header:
                section_type = "Ingress"
            elif "Egress" in section_header:
                section_type = "Egress"
            elif "Transit" in section_header:
                section_type = "Transit"
            else:
                continue
            
            # Extract total sessions from header
            total_match = re.search(r'(\d+)\s+sessions', section_header)
            total_sessions = int(total_match.group(1)) if total_match else 0
            
            # Extract summary line (Total X displayed, Up Y, Down Z)
            summary_match = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', section_content)
            sessions_up = int(summary_match.group(2)) if summary_match else 0
            sessions_down = int(summary_match.group(3)) if summary_match else 0
            
            # Parse entries - pattern for data rows
            # Format: To From State Rt Style Labelin Labelout LSPname
            pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(Up|Down)\s+(\d+)\s+(\d+)\s+(\w+)\s+(\S+)\s+(\S+)\s+(.+?)(?=\n|$)'
            
            entries = []
            for match in re.finditer(pattern, section_content, re.MULTILINE):
                entry = RsvpSessionEntry(
                    to_address=match.group(1),
                    from_address=match.group(2),
                    state=match.group(3),
                    rt=int(match.group(4)),
                    style=f"{match.group(5)} {match.group(6)}",
                    label_in=match.group(7),
                    label_out=match.group(8),
                    lsp_name=match.group(9).strip()
                )
                entries.append(entry)
            
            # Create section object
            rsvp_section = RsvpSection(
                section_type=section_type,
                total_sessions=total_sessions,
                sessions_up=sessions_up,
                sessions_down=sessions_down,
                entries=entries
            )
            
            # Assign to appropriate section
            if section_type == "Ingress":
                result.ingress = rsvp_section
            elif section_type == "Egress":
                result.egress = rsvp_section
            elif section_type == "Transit":
                result.transit = rsvp_section
        
        result_dict = asdict(result)
        print(result_dict)
        return result_dict
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_rsvp_neighbor_no-more.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}
def parse_show_rsvp(folder_path: str) -> Dict[str, Any]:
    """Parse show rsvp output"""
    try:
        with open(f"{folder_path}/show_rsvp.txt", "r") as f:
            text_content = f.read()
        
        print(text_content, "\n")
        
        result = ShowRsvpData()
        
        # Split by sections (Ingress, Egress, Transit)
        sections = re.split(r'((?:Ingress|Egress|Transit) RSVP: \d+ sessions)', text_content)
        
        for i in range(1, len(sections), 2):
            section_header = sections[i].strip()
            section_content = sections[i + 1] if i + 1 < len(sections) else ""
            
            # Determine section type and extract total sessions from header
            section_type = None
            total_sessions = 0
            
            if "Ingress" in section_header:
                section_type = "Ingress"
                total_match = re.search(r'Ingress RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            elif "Egress" in section_header:
                section_type = "Egress"
                total_match = re.search(r'Egress RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            elif "Transit" in section_header:
                section_type = "Transit"
                total_match = re.search(r'Transit RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            else:
                continue
            
            # Extract summary line (Total X displayed, Up Y, Down Z)
            summary_match = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', section_content)
            sessions_up = int(summary_match.group(2)) if summary_match else 0
            sessions_down = int(summary_match.group(3)) if summary_match else 0
            
            # Parse entries - pattern for data rows
            # Format: To From State Rt Style Labelin Labelout LSPname
            pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(Up|Down)\s+(\d+)\s+(\d+)\s+(\w+)\s+(\S+)\s+(\S+)\s+(.+?)(?=\n|$)'
            
            entries = []
            for match in re.finditer(pattern, section_content, re.MULTILINE):
                entry = RsvpSessionEntry(
                    to_address=match.group(1),
                    from_address=match.group(2),
                    state=match.group(3),
                    rt=int(match.group(4)),
                    style=f"{match.group(5)} {match.group(6)}",
                    label_in=match.group(7),
                    label_out=match.group(8),
                    lsp_name=match.group(9).strip()
                )
                entries.append(entry)
            
            # Create section object
            rsvp_section = RsvpSection(
                section_type=section_type,
                total_sessions=total_sessions,
                sessions_up=sessions_up,
                sessions_down=sessions_down,
                entries=entries
            )
            
            # Assign to appropriate section
            if section_type == "Ingress":
                result.ingress = rsvp_section
            elif section_type == "Egress":
                result.egress = rsvp_section
            elif section_type == "Transit":
                result.transit = rsvp_section
        
        result_dict = asdict(result)
        print(result_dict)
        return result_dict
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_rsvp.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}    
def parse_show_mpls_lsp_unidirectional_no_more(folder_path: str) -> Dict[str, Any]:
    """Parse show mpls lsp unidirectional no more output"""
    try:
        with open(f"{folder_path}/show_mpls_lsp_unidirectional_no-more.txt", "r") as f:
            text_content = f.read()
        
        print(text_content, "\n")
        
        result = ShowMplsLspData()
        
        # Split by sections (Ingress, Egress, Transit)
        sections = re.split(r'((?:Ingress|Egress|Transit) LSP: \d+ sessions)', text_content)
        
        for i in range(1, len(sections), 2):
            section_header = sections[i].strip()
            section_content = sections[i + 1] if i + 1 < len(sections) else ""
            
            # Determine section type and extract total sessions from header
            section_type = None
            total_sessions = 0
            
            if "Ingress" in section_header:
                section_type = "Ingress"
                total_match = re.search(r'Ingress LSP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            elif "Egress" in section_header:
                section_type = "Egress"
                total_match = re.search(r'Egress LSP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            elif "Transit" in section_header:
                section_type = "Transit"
                total_match = re.search(r'Transit LSP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            else:
                continue
            
            # Extract summary line (Total X displayed, Up Y, Down Z)
            summary_match = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', section_content)
            sessions_displayed = int(summary_match.group(1)) if summary_match else 0
            sessions_up = int(summary_match.group(2)) if summary_match else 0
            sessions_down = int(summary_match.group(3)) if summary_match else 0
            
            # Parse entries - pattern for data rows
            # Format: To From State Rt Style Labelin Labelout LSPname
            pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(Up|Down)\s+(\d+)\s+(\d+)\s+(\w+)\s+(\S+)\s+(\S+)\s+(.+?)(?=\n|$)'
            
            entries = []
            for match in re.finditer(pattern, section_content, re.MULTILINE):
                entry = MplsLspEntry(
                    to_address=match.group(1),
                    from_address=match.group(2),
                    state=match.group(3),
                    rt=int(match.group(4)),
                    style=f"{match.group(5)} {match.group(6)}",
                    label_in=match.group(7),
                    label_out=match.group(8),
                    lsp_name=match.group(9).strip()
                )
                entries.append(entry)
            
            # Create section object
            mpls_lsp_section = MplsLspSection(
                section_type=section_type,
                total_sessions=total_sessions,
                sessions_displayed=sessions_displayed,
                sessions_up=sessions_up,
                sessions_down=sessions_down,
                entries=entries
            )
            
            # Assign to appropriate section
            if section_type == "Ingress":
                result.ingress = mpls_lsp_section
            elif section_type == "Egress":
                result.egress = mpls_lsp_section
            elif section_type == "Transit":
                result.transit = mpls_lsp_section
        
        result_dict = asdict(result)
        print(result_dict)
        return result_dict
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_mpls_lsp_unidirectional_no-more.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}        
def parse_show_route_table_inet0(folder_path: str) -> Dict[str, Any]:
    """Parse show route table inet.0 output"""
    try:
        with open(f"{folder_path}/show_route_table_inet0_no-more.txt", "r") as f:
            text_content = f.read()
        
        print(text_content, "\n")
        
        result = RouteTableData(
            table_name="",
            total_destinations=0,
            total_routes=0,
            active_routes=0,
            holddown_routes=0,
            hidden_routes=0,
            entries=[]
        )
        
        # Extract header information
        header_match = re.search(
            r'(inet\.0):\s+(\d+)\s+destinations,\s+(\d+)\s+routes\s+\((\d+)\s+active,\s+(\d+)\s+holddown,\s+(\d+)\s+hidden\)',
            text_content
        )
        
        if header_match:
            result.table_name = header_match.group(1)
            result.total_destinations = int(header_match.group(2))
            result.total_routes = int(header_match.group(3))
            result.active_routes = int(header_match.group(4))
            result.holddown_routes = int(header_match.group(5))
            result.hidden_routes = int(header_match.group(6))
        
        # Parse route entries
        lines = text_content.split('\n')
        
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            
            # Match destination line with route info
            # Updated pattern to handle both metrics and non-metric routes
            dest_match = re.match(
                r'([\d\.\/]+)\s+(\*?)(\[[\w\-]+\/\d+\])\s+([\w\d\s:]+?)(?:,\s+metric\s+(\d+))?$',
                line
            )
            
            if dest_match:
                destination = dest_match.group(1)
                flags = dest_match.group(2)
                protocol_pref = dest_match.group(3)
                age = dest_match.group(4).strip()
                metric = int(dest_match.group(5)) if dest_match.group(5) else 0
                
                # Extract protocol and preference from [Protocol/Preference]
                protocol_match = re.search(r'\[([\w\-]+)/(\d+)\]', protocol_pref)
                protocol = protocol_match.group(1) if protocol_match else ""
                preference = int(protocol_match.group(2)) if protocol_match else 0
                
                # Look for next hop line (starts with ">")
                next_hop = ""
                interface = ""
                
                if i + 1 < len(lines):
                    next_line = lines[i + 1].strip()
                    if next_line.startswith('>'):
                        # Format: > to next_hop via interface
                        hop_match = re.search(r'>\s+to\s+([\d\.]+)\s+via\s+([\w\-\.\/]+)', next_line)
                        if hop_match:
                            next_hop = hop_match.group(1)
                            interface = hop_match.group(2)
                        else:
                            # Format: > via interface (for Direct routes)
                            hop_match2 = re.search(r'>\s+via\s+([\w\-\.\/]+)', next_line)
                            if hop_match2:
                                interface = hop_match2.group(1)
                        i += 1
                    elif 'Local via' in next_line:
                        # Format: Local via interface
                        hop_match3 = re.search(r'Local via\s+([\w\-\.\/]+)', next_line)
                        if hop_match3:
                            interface = hop_match3.group(1)
                            next_hop = "Local"
                        i += 1
                
                entry = RouteEntry(
                    destination=destination,
                    protocol=protocol,
                    preference=preference,
                    metric=metric,
                    age=age,
                    next_hop=next_hop,
                    interface=interface,
                    flags=flags
                )
                result.entries.append(entry)
            
            i += 1
        
        result_dict = asdict(result)
        print(result_dict)
        return result_dict
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_route_table_inet0_no-more.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}
    """Parse show rsvp session no more output"""
    try:
        with open(f"{folder_path}/show_rsvp_session_no-more.txt", "r") as f:
            text_content = f.read()
        
        print(text_content, "\n")
        
        result = ShowRsvpSessionData()
        
        # Split by sections (Ingress, Egress, Transit)
        sections = re.split(r'((?:Ingress|Egress|Transit) RSVP: \d+ sessions)', text_content)
        
        for i in range(1, len(sections), 2):
            section_header = sections[i].strip()
            section_content = sections[i + 1] if i + 1 < len(sections) else ""
            
            # Determine section type and extract total sessions from header
            section_type = None
            total_sessions = 0
            
            if "Ingress" in section_header:
                section_type = "Ingress"
                total_match = re.search(r'Ingress RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            elif "Egress" in section_header:
                section_type = "Egress"
                total_match = re.search(r'Egress RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            elif "Transit" in section_header:
                section_type = "Transit"
                total_match = re.search(r'Transit RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            else:
                continue
            
            # Extract summary line (Total X displayed, Up Y, Down Z)
            summary_match = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', section_content)
            sessions_displayed = int(summary_match.group(1)) if summary_match else 0
            sessions_up = int(summary_match.group(2)) if summary_match else 0
            sessions_down = int(summary_match.group(3)) if summary_match else 0
            
            # Parse entries - pattern for data rows
            # Format: To From State Rt Style Labelin Labelout LSPname
            pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(Up|Down)\s+(\d+)\s+(\d+)\s+(\w+)\s+(\S+)\s+(\S+)\s+(.+?)(?=\n|$)'
            
            entries = []
            for match in re.finditer(pattern, section_content, re.MULTILINE):
                entry = RsvpSessionEntry(
                    to_address=match.group(1),
                    from_address=match.group(2),
                    state=match.group(3),
                    rt=int(match.group(4)),
                    style=f"{match.group(5)} {match.group(6)}",
                    label_in=match.group(7),
                    label_out=match.group(8),
                    lsp_name=match.group(9).strip()
                )
                entries.append(entry)
            
            # Create section object
            rsvp_session_section = RsvpSessionSection(
                section_type=section_type,
                total_sessions=total_sessions,
                sessions_displayed=sessions_displayed,
                sessions_up=sessions_up,
                sessions_down=sessions_down,
                entries=entries
            )
            
            # Assign to appropriate section
            if section_type == "Ingress":
                result.ingress = rsvp_session_section
            elif section_type == "Egress":
                result.egress = rsvp_session_section
            elif section_type == "Transit":
                result.transit = rsvp_session_section
        
        result_dict = asdict(result)
        print(result_dict)
        return result_dict
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_rsvp_session_no-more.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}

    """Parse show rsvp session no more output"""
    try:
        with open(f"{folder_path}/show_rsvp_session_no-more.txt", "r") as f:
            text_content = f.read()
        
        print(text_content, "\n")
        print("================")
        result = ShowRsvpSessionDataV2()
        
        # Split by sections (Ingress, Egress, Transit)
        sections = re.split(r'((?:Ingress|Egress|Transit) RSVP: \d+ sessions)', text_content)
        
        for i in range(1, len(sections), 2):
            section_header = sections[i].strip()
            section_content = sections[i + 1] if i + 1 < len(sections) else ""
            
            # Determine section type and extract total sessions from header
            section_type = None
            total_sessions = 0
            
            if "Ingress" in section_header:
                section_type = "Ingress"
                total_match = re.search(r'Ingress RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            elif "Egress" in section_header:
                section_type = "Egress"
                total_match = re.search(r'Egress RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            elif "Transit" in section_header:
                section_type = "Transit"
                total_match = re.search(r'Transit RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            else:
                continue
            
            # Extract summary line (Total X displayed, Up Y, Down Z)
            summary_match = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', section_content)
            sessions_displayed = int(summary_match.group(1)) if summary_match else 0
            sessions_up = int(summary_match.group(2)) if summary_match else 0
            sessions_down = int(summary_match.group(3)) if summary_match else 0
            
            # Parse entries - pattern for data rows
            # Format: To From State Rt Style Labelin Labelout LSPname
            pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(Up|Down)\s+(\d+)\s+(\d+)\s+(\w+)\s+(\S+)\s+(\S+)\s+(.+?)(?=\n|$)'
            
            entries = []
            for match in re.finditer(pattern, section_content, re.MULTILINE):
                entry = RsvpSessionEntryV2(
                    to_address=match.group(1),
                    from_address=match.group(2),
                    state=match.group(3),
                    rt=int(match.group(4)),
                    style=f"{match.group(5)} {match.group(6)}",
                    label_in=match.group(7),
                    label_out=match.group(8),
                    lsp_name=match.group(9).strip()
                )
                entries.append(entry)
            
            # Create section object
            rsvp_session_section = RsvpSessionSectionV2(
                section_type=section_type,
                total_sessions=total_sessions,
                sessions_displayed=sessions_displayed,
                sessions_up=sessions_up,
                sessions_down=sessions_down,
                entries=entries
            )
            
            # Assign to appropriate section
            if section_type == "Ingress":
                result.ingress = rsvp_session_section
            elif section_type == "Egress":
                result.egress = rsvp_session_section
            elif section_type == "Transit":
                result.transit = rsvp_session_section
        
        result_dict = asdict(result)
        print(result_dict)
        return result_dict
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_rsvp_session_no-more.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}
def parse_show_rsvp_session_no_more(folder_path: str) -> Dict[str, Any]:
    """Parse show rsvp session no more output"""
    try:
        with open(f"{folder_path}/show_rsvp_session_no-more.txt", "r") as f:
            text_content = f.read()
        
        print(text_content, "\n")
        print("==========")
        result = ShowRsvpSessionData()
        
        # Split by sections (Ingress, Egress, Transit)
        sections = re.split(r'((?:Ingress|Egress|Transit) RSVP: \d+ sessions)', text_content)
        
        for i in range(1, len(sections), 2):
            section_header = sections[i].strip()
            section_content = sections[i + 1] if i + 1 < len(sections) else ""
            
            # Determine section type and extract total sessions from header
            section_type = None
            total_sessions = 0
            
            if "Ingress" in section_header:
                section_type = "Ingress"
                total_match = re.search(r'Ingress RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            elif "Egress" in section_header:
                section_type = "Egress"
                total_match = re.search(r'Egress RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            elif "Transit" in section_header:
                section_type = "Transit"
                total_match = re.search(r'Transit RSVP: (\d+) sessions', section_header)
                total_sessions = int(total_match.group(1)) if total_match else 0
            else:
                continue
            
            # Extract summary line (Total X displayed, Up Y, Down Z)
            summary_match = re.search(r'Total\s+(\d+)\s+displayed,\s+Up\s+(\d+),\s+Down\s+(\d+)', section_content)
            sessions_displayed = int(summary_match.group(1)) if summary_match else 0
            sessions_up = int(summary_match.group(2)) if summary_match else 0
            sessions_down = int(summary_match.group(3)) if summary_match else 0
            
            # Parse entries - pattern for data rows
            # Format: To From State Rt Style Labelin Labelout LSPname
            pattern = r'(\d+\.\d+\.\d+\.\d+)\s+(\d+\.\d+\.\d+\.\d+)\s+(Up|Down)\s+(\d+)\s+(\d+)\s+(\w+)\s+(\S+)\s+(\S+)\s+(.+?)(?=\n|$)'
            
            entries = []
            for match in re.finditer(pattern, section_content, re.MULTILINE):
                entry = RsvpSessionEntry(
                    to_address=match.group(1),
                    from_address=match.group(2),
                    state=match.group(3),
                    rt=int(match.group(4)),
                    style=f"{match.group(5)} {match.group(6)}",
                    label_in=match.group(7),
                    label_out=match.group(8),
                    lsp_name=match.group(9).strip()
                )
                entries.append(entry)
            
            # Create section object
            rsvp_session_section = RsvpSessionSection(
                section_type=section_type,
                total_sessions=total_sessions,
                sessions_displayed=sessions_displayed,
                sessions_up=sessions_up,
                sessions_down=sessions_down,
                entries=entries
            )
            
            # Assign to appropriate section
            if section_type == "Ingress":
                result.ingress = rsvp_session_section
            elif section_type == "Egress":
                result.egress = rsvp_session_section
            elif section_type == "Transit":
                result.transit = rsvp_session_section
        
        result_dict = asdict(result)
        print(result_dict)
        return result_dict
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_rsvp_session_no-more.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python mx_parser.py <folder_path>")
        sys.exit(1)
 
    folder_path = sys.argv[1]
    results = {}
    results["parse_show_rsvp_session_no_more"] = parse_show_rsvp_session_no_more(folder_path)
