import time
import subprocess
import os
import random
import tempfile
import shutil
import statistics

def run_command_and_time(cmd, cwd):
    """Run the given command in the specified directory and return the elapsed time."""
    start = time.perf_counter()
    subprocess.run(cmd, cwd=cwd, shell=True, check=True)
    end = time.perf_counter()
    return end - start

def benchmark_worker(commit_hashes, worktrees, command, subdir, n_runs, results_dict):
    """Run the benchmark, ensuring each commit runs exactly n times."""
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

        runtime = run_command_and_time(command, run_dir)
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
    import argparse

    # Argument parsing
    parser = argparse.ArgumentParser(description="Benchmark different git commits.")
    parser.add_argument("repo", help="Absolute path to the git repo")
    parser.add_argument("commits", nargs='+', help="Commit hashes to benchmark (at least 2 for t-test)")
    parser.add_argument("--subdir", default=".", help="Subdirectory inside repo to cd into before running the command")
    parser.add_argument("--command", required=True, help="Shell command to run in each commit's subdir")
    parser.add_argument("--runs", type=int, default=5, help="Number of total runs for each commit")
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
        benchmark_worker(args.commits, worktrees, args.command, args.subdir, args.runs, results)

        # Print stats for all commits
        # Print stats for all commits
        for commit, times in results.items():
    	    print("========================================")
    	    print(f"Commit: {commit}")
    	    print(f"Times: {times}")
    	    print("========================================")
            print_stats(commit, times)

    finally:
        # Clean up worktrees
        for commit, base_dir in worktrees.items():
            subprocess.run(["git", "worktree", "remove", "--force", base_dir], check=True)
            shutil.rmtree(base_dir, ignore_errors=True)

if __name__ == "__main__":
    main()
