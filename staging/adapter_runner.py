import os
import shutil
from command_segmenter import (
    read_mx80_show_commands,
    extract_show_arp_output_1,
    extract_show_vrrp_summary_output_2,
    extract_show_lldp_neighbors_output_3,
    extract_show_bfd_session_output_4,
    extract_show_rsvp_neighbor_output_5,
    extract_show_rsvp_session_output_6,
    extract_show_route_table_inet0_output_7,
    extract_show_route_table_inet3_output_8,
    extract_show_route_table_mpls0_output_9,
    extract_show_mpls_interface_output_10,
    extract_show_mpls_lsp_output_11,
    extract_show_mpls_lsp_p2mp_output_12,
    extract_show_bgp_summary_output_13,
    extract_show_bgp_neighbor_output_14,
    extract_show_isis_adjacency_extensive_output_15,
    extract_show_route_summary_output_16,
    extract_show_rsvp_session_match_dn_output_17,
    extract_show_mpls_lsp_unidirectional_match_dn_output_18,
    extract_show_rsvp_session_first_output_19,
    extract_show_rsvp_session_second_output_20,
    extract_show_rsvp_session_ma_output_21,
    extract_show_mpls_lsp_unidirectional_output_22
)


def setup_output_folder(folder_name):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(current_dir)
    output_folder = os.path.join(parent_dir, folder_name)
    
    if os.path.exists(output_folder):
        shutil.rmtree(output_folder)
    
    os.makedirs(output_folder)
    
    return output_folder


def save_output_to_file(output_folder, filename, content):
    file_path = os.path.join(output_folder, filename)
    
    try:
        # Handle None content
        if content is None:
            with open(file_path, 'w') as f:
                f.write("empty")
            return
            
        cleaned_content = content.strip()
        if cleaned_content == "":
            cleaned_content = "empty"
            
        with open(file_path, 'w') as f:
            f.write(cleaned_content)
    except Exception as e:
        print(f"Error saving {filename}: {e}")


def run_extraction_pipeline(input_file="juniper_show_command.txt", output_folder_name="extracted_commands"):
    print("JUNIPER COMMAND EXTRACTION PIPELINE")
    print("=" * 60)
    
    output_folder = setup_output_folder(output_folder_name)
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    input_file_path = os.path.join(current_dir, input_file)
    file_content = read_mx80_show_commands(file_path=input_file_path)
    
    if not file_content:
        print("Failed to read input file. Exiting.")
        return
    
    extractions = [
        (extract_show_arp_output_1, "show_arp_no-resolve_no-more.txt"),
        (extract_show_vrrp_summary_output_2, "show_vrrp_summary_no-more.txt"),
        (extract_show_lldp_neighbors_output_3, "show_lldp_neighbors_no-more.txt"),
        (extract_show_bfd_session_output_4, "show_bfd_session_no-more.txt"),
        (extract_show_rsvp_neighbor_output_5, "show_rsvp_neighbor_no-more.txt"),
        (extract_show_rsvp_session_output_6, "show_rsvp_session_no-more.txt"),
        (extract_show_route_table_inet0_output_7, "show_route_table_inet0_no-more.txt"),
        (extract_show_route_table_inet3_output_8, "show_route_table_inet3_no-more.txt"),
        (extract_show_route_table_mpls0_output_9, "show_route_table_mpls0_no-more.txt"),
        (extract_show_mpls_interface_output_10, "show_mpls_interface_no-more.txt"),
        (extract_show_mpls_lsp_output_11, "show_mpls_lsp_no-more.txt"),
        (extract_show_mpls_lsp_p2mp_output_12, "show_mpls_lsp_p2mp_no-more.txt"),
        (extract_show_bgp_summary_output_13, "show_bgp_summary_no-more.txt"),
        (extract_show_bgp_neighbor_output_14, "show_bgp_neighbor_no-more.txt"),
        (extract_show_isis_adjacency_extensive_output_15, "show_isis_adjacency_extensive_no-more.txt"),
        (extract_show_route_summary_output_16, "show_route_summary_no-more.txt"),
        (extract_show_rsvp_session_match_dn_output_17, "show_rsvp_session_match_DN_no-more.txt"),
        (extract_show_mpls_lsp_unidirectional_match_dn_output_18, "show_mpls_lsp_unidirectional_match_Dn_no-more.txt"),
        (extract_show_rsvp_session_first_output_19, "show_rsvp_session_first_occurrence.txt"),
        (extract_show_rsvp_session_second_output_20, "show_rsvp_session_second_occurrence.txt"),
        (extract_show_rsvp_session_ma_output_21, "show_rsvp_session_ma_no-more.txt"),
        (extract_show_mpls_lsp_unidirectional_output_22, "show_mpls_lsp_unidirectional_no-more.txt")
    ]
    
    print(f"Extracting {len(extractions)} command outputs...")
    print("-" * 60)
    
    success_count = 0
    failed_files = []
    
    for extract_func, filename in extractions:
        try:
            # Try to extract the content
            output = extract_func(file_content)
            # If extraction succeeds, save the content
            save_output_to_file(output_folder, filename, output)
            success_count += 1
        except Exception as e:
            # If extraction fails, create an empty file
            try:
                file_path = os.path.join(output_folder, filename)
                with open(file_path, 'w') as f:
                    f.write("empty")
                failed_files.append((filename, str(e)))
            except Exception as save_error:
                failed_files.append((filename, f"Extraction: {e}, Save: {save_error}"))
    
    # Print only failed extractions
    if failed_files:
        print("\nFailed extractions (empty files created):")
        print("-" * 60)
        for filename, error in failed_files:
            print(f"{filename}: {error}")
        print("-" * 60)
    
    # Summary
    print(f"\nExtraction complete!")
    print(f"Successfully extracted: {success_count}/{len(extractions)} commands")
    
    if failed_files:
        print(f"Failed (empty files): {len(failed_files)} commands")
    
    print(f"Output folder: {output_folder}")


if __name__ == "__main__":
    run_extraction_pipeline(
        input_file="juniper_show_command.txt",
        output_folder_name="post_check_ouputs"
    )