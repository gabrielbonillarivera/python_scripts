import os
import shutil
import statistics
import subprocess
import tempfile
import threading
import time

def run_command_and_time(cmd, cwd, n_runs):
    runtimes = []
    for _ in range(n_runs):
        start = time.perf_counter()
        subprocess.run(cmd, cwd=cwd, shell=True, check=True)
        end = time.perf_counter()
        runtimes.append(end - start)
    return runtimes

def benchmark_worker(commit_hash, run_dir, command, n_runs, results_dict):
    runtimes = run_command_and_time(command, run_dir, n_runs)
    results_dict[commit_hash] = runtimes

def print_stats(commit_hash, runtimes):
    print(f"\n=== Stats for commit {commit_hash[:7]} ===")
    print(f"Runs:   {len(runtimes)}")
    print(f"Mean:   {statistics.mean(runtimes):.4f} sec")
    print(f"Median: {statistics.median(runtimes):.4f} sec")
    print(f"Min:    {min(runtimes):.4f} sec")
    print(f"Max:    {max(runtimes):.4f} sec")
    if len(runtimes) > 1:
        print(f"Stddev: {statistics.stdev(runtimes):.4f} sec")

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Benchmark different git commits.")
    parser.add_argument("repo", help="Absolute path to the git repo")
    parser.add_argument("commits", nargs='+', help="Commit hashes to benchmark")
    parser.add_argument("--subdir", default=".", help="Subdirectory inside repo to cd into")
    parser.add_argument("--command", required=True, help="Shell command to run in each commit's subdir")
    parser.add_argument("--runs", type=int, default=5, help="Number of runs per commit")
    args = parser.parse_args()

    worktrees = {}
    results = {}
    threads = []

    try:
        for commit in args.commits:
            temp_dir = tempfile.mkdtemp(prefix=f"wt_{commit[:7]}_")
            subprocess.run(["git", "worktree", "add", temp_dir, commit], cwd=args.repo, check=True)
            run_dir = os.path.join(temp_dir, args.subdir)
            worktrees[commit] = run_dir

        for commit in args.commits:
            thread = threading.Thread(
                target=benchmark_worker,
                args=(commit, worktrees[commit], args.command, args.runs, results)
            )
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        for commit, times in results.items():
            print_stats(commit, times)

    finally:
        for commit, run_dir in worktrees.items():
            base_dir = os.path.dirname(run_dir)
            subprocess.run(["git", "worktree", "remove", "--force", base_dir], check=True)
            shutil.rmtree(base_dir, ignore_errors=True)

if __name__ == "__main__":
    main()
