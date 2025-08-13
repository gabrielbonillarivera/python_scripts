import subprocess
import re
from statistics import mean, median, stdev

NUM_RUNS = 30
COMMAND = "runRedline -local -e 'source /tmp/bonillar/perf_sourceme'"  # replace with your actual command
PERF_FILE = "/tmp/bonillar/decode.log"  # the file where the output is saved
REGEX = r"Parsing TAP Crif took (\d+)ms"
results = []

for i in range(NUM_RUNS):
    print(f"Run {i+1}/{NUM_RUNS}")
    
    # Run the Java command
    subprocess.run(COMMAND, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Read and extract the timing
    with open(PERF_FILE, "r") as f:
        contents = f.read()
        match = re.search(REGEX, contents)
        if match:
            value = int(match.group(1))
            results.append(value)
        else:
            print(f"❌ No match found in run {i+1}")

# Show statistics
if results:
    print("\n--- Results ---")
    print(f"Runs:   {len(results)}")
    print(f"Mean:   {mean(results):.2f} ms")
    print(f"Median: {median(results):.2f} ms")
    print(f"Stddev: {stdev(results):.2f} ms")
    print(f"Min:    {min(results)} ms")
    print(f"Max:    {max(results)} ms")
else:
    print("⚠️ No valid results collected.")
