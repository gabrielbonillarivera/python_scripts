import os
import shutil
import subprocess
import tempfile
import random
import re
import statistics
import argparse

def extract_runtime_from_file(file_path, regex):
    """Extract the runtime from the specified text file using the provided regex."""
    with open(file_path, 'r') as file:
        content = file.read()
    match = re.search(regex, content)
    if match:
        return int(match.group(1))  # Capture the runtime as an integer (in ms)
    else:
        print(f"Error: Runtime not found in {file_path}")
        return None

def benchmark_worker(commit_hashes, worktrees, command, subdir, n_runs, results_dict, runtime_regex, log_file_path):
    """Run the benchmark, extracting runtime from a text file."""
    runtimes = {commit: [] for commit in commit_hashes}
    run_counts = {commit: 0 for commit in commit_hashes}  # Track the number of runs for each commit

    # Total number of runs to execute (n runs for each commit)
    total_runs = n_runs * len(commit_hashes)

    # Run the benchmark for a total of `total_runs`
    for _ in range(total_runs):
        # Randomly select a commit that hasn't yet reached the max runs
        available_commits = [commit for commit in commit_hashes if run_counts[commit] < n_runs]
        selected_commit = random.choice(available_commits)

        # Run the benchmark for the selected commit
        run_dir = os.path.join(worktrees[selected_commit], subdir)  # Change to the subdir inside the worktree

        if not os.path.isdir(run_dir):  # Check if the subdir exists
            print(f"Warning: Subdirectory {subdir} does not exist in commit {selected_commit}. Skipping this run.")
            continue

        # Run the command
        subprocess.run(command, cwd=run_dir, shell=True, check=True)

        # Extract the runtime from the specified text file using the regex
        runtime = extract_runtime_from_file(log_file_path, runtime_regex)
        if runtime is not None:
            runtimes[selected_commit].append(runtime)
            run_counts[selected_commit] += 1  # Increment the run count for the selected commit

    # Store results in the provided dictionary
    for commit, times in runtimes.items():
        results_dict[commit] = times

def print_stats(commit, runtimes):
    """Print statistics for the given commit."""
    print(f"\n=== Stats for commit {commit[:7]} ===")
    print(f"Runs:   {len(runtimes)}")
    print(f"Mean:   {statistics.mean(runtimes):.4f} sec")
    print(f"Median: {statistics.median(runtimes):.4f} sec")
    print(f"Min:    {min(runtimes):.4f} sec")
    print(f"Max:    {max(runtimes):.4f} sec")
    if len(runtimes) > 1:
        print(f"Stddev: {statistics.stdev(runtimes):.4f} sec")

def main():
    # Argument parsing
    parser = argparse.ArgumentParser(description="Benchmark different git commits.")
    parser.add_argument("repo", help="Absolute path to the git repo")
    parser.add_argument("commits", nargs='+', help="Commit hashes to benchmark")
    parser.add_argument("--subdir", default=".", help="Subdirectory inside repo to cd into before running the command")
    parser.add_argument("--command", required=True, help="Shell command to run in each commit's subdir")
    parser.add_argument("--runs", type=int, default=5, help="Number of total runs for each commit")
    parser.add_argument("--runtime_regex", required=True, help="Regex to extract runtime from log files")
    parser.add_argument("--log_file_path", required=True, help="Path to the text file containing the runtime log")
    args = parser.parse_args()

    worktrees = {}
    results = {}

    try:
        # Prepare worktrees for each commit
        for commit in args.commits:
            temp_dir = tempfile.mkdtemp(prefix=f"wt_{commit[:7]}_")
            subprocess.run(["git", "worktree", "add", temp_dir, commit], cwd=args.repo, check=True)
            worktrees[commit] = temp_dir

        # Run the benchmark with random commit selection for each iteration
        benchmark_worker(args.commits, worktrees, args.command, args.subdir, args.runs, results, args.runtime_regex, args.log_file_path)

        # Print stats for all commits
        for commit, times in results.items():
            print_stats(commit, times)

    finally:
        # Clean up worktrees
        for commit, base_dir in worktrees.items():
            subprocess.run(["git", "worktree", "remove", "--force", base_dir], check=True)
            shutil.rmtree(base_dir, ignore_errors=True)

if __name__ == "__main__":
    main()
