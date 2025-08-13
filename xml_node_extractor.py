import gzip
import xml.etree.ElementTree as ET

def find_node_by_name(parent, tag, target_name):
    """
    Find a child node with the given tag and a <name> subelement equal to target_name
    """
    for elem in parent.findall(tag):
        name_elem = elem.find('name')
        if name_elem is not None and name_elem.text == target_name:
            return elem
    return None

def extract_register_chain(input_path, output_path, register_file_name, register_chain_name):
    with gzip.open(input_path, 'rt', encoding='ISO-8859-1') as f:
        tree = ET.parse(f)
        root = tree.getroot()

    register_file = find_node_by_name(root, './/registerFile', register_file_name)
    if register_file is None:
        print(f"No <registerFile> with <name>{register_file_name}</name> found.")
        return

    register_chain = find_node_by_name(register_file, 'registerChain', register_chain_name)
    if register_chain is None:
        print(f"No <registerChain> with <name>{register_chain_name}</name> found inside <registerFile>{register_file_name}</registerFile>.")
        return

    with open(output_path, 'w', encoding='utf-8') as out:
        xml_str = ET.tostring(register_chain, encoding='unicode')
        out.write(xml_str)

    print(f"<registerChain> '{register_chain_name}' extracted to: {output_path}")

# Example usage:
# python extract_register_chain_by_name.py input.xml.gz output.xml MyRegisterFile MyRegisterChain

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 5:
        print("Usage: python extract_register_chain_by_name.py input.xml.gz output.xml <registerFileName> <registerChainName>")
    else:
        extract_register_chain(
            input_path=sys.argv[1],
            output_path=sys.argv[2],
            register_file_name=sys.argv[3],
            register_chain_name=sys.argv[4]
        )
