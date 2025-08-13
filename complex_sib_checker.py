import re
import sys

def extract_binary(line):
    """Extract the binary number after '==' from the line."""
    match = re.search(r"==\s*'B([01]+)", line)
    return match.group(1) if match else None

def check_pairs(filename):
    with open(filename, "r", encoding="utf-8") as f:
        lines = f.readlines()

    binaries = [extract_binary(line) for line in lines]

    for i in range(0, len(binaries), 2):
        first = binaries[i]
        second = binaries[i+1] if i+1 < len(binaries) else None

        if first is None or second is None:
            print(f"Pair starting at line {i}: Missing binary number")
        elif first != second:
            print(f"Pair starting at line {i}: MISMATCH ({first} != {second})")
        else:
            print(f"Pair starting at line {i}: Match ({first})")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <filename>")
        sys.exit(1)

    check_pairs(sys.argv[1])
