import sys
import argparse
from .docker_utils import run_docker_command

def main():
    parser = argparse.ArgumentParser(description="Run Docker commands with automatic path conversion.")
    parser.add_argument('docker_command', help="Docker command to run (e.g., 'run')")
    parser.add_argument('docker_args', nargs=argparse.REMAINDER, help="Arguments for the Docker command")
    args = parser.parse_args()

    # Prepend the docker command to the args and call the function to run it
    command_args = [args.docker_command] + args.docker_args
    run_docker_command(command_args)
    
if __name__ == "__main__":
    main()
