#!/usr/bin/env python3
"""docker_cleaner.py - clean up Docker disk usage via the docker CLI.

Commands:
  prune-images       Remove dangling images
  prune-containers   Remove exited containers
  prune-volumes      Remove unused volumes
  prune-all          Run every prune above

Global:
  --dry-run          Print what would be removed without deleting anything
"""

import argparse
import subprocess
import sys


def run(cmd, dry_run):
    if dry_run:
        print(f"[dry-run] docker {' '.join(cmd)}")
        return 0
    try:
        result = subprocess.run(["docker"] + cmd, capture_output=True, text=True)
    except FileNotFoundError:
        sys.exit("docker CLI not found. Install Docker and try again.")
    if result.stdout:
        print(result.stdout.rstrip())
    if result.returncode != 0 and result.stderr:
        print(result.stderr.rstrip(), file=sys.stderr)
    return result.returncode


def find_dangling(dry_run):
    result = subprocess.run(["docker", "images", "-f", "dangling=true", "-q"],
                            capture_output=True, text=True)
    if result.returncode != 0:
        return []
    ids = [line for line in result.stdout.splitlines() if line.strip()]
    print(f"{len(ids)} dangling image(s) found.")
    return ids


def prune_images(dry_run):
    print("== Pruning dangling images ==")
    if dry_run:
        find_dangling(True)
        run(["image", "prune", "-f"], True)
        return
    run(["image", "prune", "-f"])


def prune_containers(dry_run):
    print("== Pruning exited containers ==")
    if dry_run:
        result = subprocess.run(["docker", "ps", "-a", "-q", "-f", "status=exited"],
                                capture_output=True, text=True)
        count = len([l for l in result.stdout.splitlines() if l.strip()])
        print(f"{count} exited container(s) would be removed.")
        run(["container", "prune", "-f"], True)
        return
    run(["container", "prune", "-f"])


def prune_volumes(dry_run):
    print("== Pruning unused volumes ==")
    if dry_run:
        run(["volume", "prune", "-f"], True)
        return
    run(["volume", "prune", "-f"])


def prune_build_cache(dry_run):
    print("== Pruning build cache ==")
    if dry_run:
        run(["builder", "prune", "-f"], True)
        return
    run(["builder", "prune", "-f"])


def main():
    parser = argparse.ArgumentParser(
        prog="docker-cleaner",
        description="Wrapper around the docker CLI for disk cleanup.")
    parser.add_argument("--dry-run", action="store_true",
                        help="show what would be removed, do not delete")
    sub = parser.add_subparsers(dest="command", metavar="command")
    sub.add_parser("prune-images", help="remove dangling images")
    sub.add_parser("prune-containers", help="remove exited containers")
    sub.add_parser("prune-volumes", help="remove unused volumes")
    sub.add_parser("prune-cache", help="remove build cache")
    sub.add_parser("prune-all", help="run all prunes")
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command in ("prune-images", "prune-all"):
        prune_images(args.dry_run)
    if args.command in ("prune-containers", "prune-all"):
        prune_containers(args.dry_run)
    if args.command in ("prune-volumes", "prune-all"):
        prune_volumes(args.dry_run)
    if args.command in ("prune-cache", "prune-all"):
        prune_build_cache(args.dry_run)


if __name__ == "__main__":
    main()
