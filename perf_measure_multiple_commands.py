import subprocess
import time
from statistics import mean, median, stdev

NUM_RUNS = 5

# List of commands to benchmark
COMMANDS = [
    "runRedline -local -e 'source ",
    "runRedline -local -e 'generateModelBuildInfo -ps diamondrapids-ap-ucc-x1-class_a0'",
    "runRedline -local -e 'generateModelBuildInfo -ps clearwaterforest-ap-hvm_a0'",
    "runRedline -local -e 'generateModelBuildInfo -ps novalake-class-s-28c-18a_a0'"	
	# Add more commands here as needed
]

# Dictionary to hold timing results per command
timing_results = {cmd: [] for cmd in COMMANDS}

for cmd in COMMANDS:
    print(f"\nRunning benchmark for command: {cmd}\n")
    for i in range(NUM_RUNS):
        print(f"Run {i+1}/{NUM_RUNS}...", end="")

        start_time = time.perf_counter()
        subprocess.run(cmd, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        end_time = time.perf_counter()

        elapsed_ms = (end_time - start_time) * 1000
        timing_results[cmd].append(elapsed_ms)

        print(f"{elapsed_ms:.2f} ms")

# Show timing statistics
for cmd in COMMANDS:
    print(f"\n=== Stats for: {cmd} ===")
    real_times = timing_results[cmd]
    print(f"  Runs:   {len(real_times)}")
    print(f"  Mean:   {mean(real_times):.2f} ms")
    print(f"  Median: {median(real_times):.2f} ms")
    print(f"  Stddev: {stdev(real_times):.2f} ms")
    print(f"  Min:    {min(real_times):.2f} ms")
    print(f"  Max:    {max(real_times):.2f} ms")
