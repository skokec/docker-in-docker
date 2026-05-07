# docker-in-docker

A small Python CLI wrapper for running `docker` commands from inside a container when the real Docker daemon lives on the host and is exposed via `/var/run/docker.sock`.

## What problem it solves

When you run `docker` inside a container, bind-mount paths are interpreted by the **host Docker daemon**, not by the inner container. That means a command like:

```bash
docker run -v /workspace:/app image
```

fails or mounts the wrong thing if `/workspace` only exists **inside** the current container.

This tool inspects the current container's mounts, maps inner-container paths back to their host paths, and rewrites the relevant arguments before forwarding the command to the real `docker` CLI.

## What it currently rewrites

The wrapper intentionally handles only host-side path arguments that should be translated:

- `docker run` and `docker create`
  - `-v`, `--volume`
  - `--mount`, including `--mount=...`
- `docker build`
  - build context path
  - `-f`, `--file`, including `--file=...`

It does **not** rewrite container-internal paths such as:

- `-w`, `--workdir`
- `--tmpfs` target paths

That distinction matters, because those paths belong to the *new* container being launched, not to the host.

## Example

Suppose the current container was started with:

```bash
docker run -v /home/domen/project:/workspace ...
```

and from inside that container you run:

```bash
docker_in_docker run -v /workspace/data:/data alpine ls /data
```

The wrapper will translate `/workspace/data` into `/home/domen/project/data` before calling:

```bash
docker run -v /home/domen/project/data:/data alpine ls /data
```

## Installation

```bash
pip install docker-in-docker
```

or locally:

```bash
pip install .
```

## Usage

```bash
docker_in_docker <docker-subcommand> [docker-args...]
```

Examples:

```bash
docker_in_docker run -v ./outputs:/outputs alpine ls /outputs
docker_in_docker run --mount type=bind,src=./src,target=/src alpine ls /src
docker_in_docker build -f ./Dockerfile .
```

## Requirements

- Linux
- Docker CLI available in `PATH`
- `/var/run/docker.sock` mounted into the current container
- The current process must be running inside a Docker container started by the host daemon

## Sanity check of the implementation

The original code had the right core idea, but a few behaviors did not match Docker semantics:

- it rewrote `-w/--workdir`, which is a path **inside the child container**, not a host path
- it rewrote `--tmpfs`, which also targets the child container namespace
- it did not properly support `--mount=...` inline syntax
- it did not handle `docker build` context and Dockerfile paths despite the package description claiming build support
- `requirements.txt` incorrectly listed `json`, which is part of the Python standard library

Those issues are fixed in this cleaned-up version.

## Limitations

This is still a lightweight wrapper, not a full Docker CLI parser. In particular:

- it focuses on the most useful path-rewriting cases
- it assumes local host-path mappings from the current container mounts
- it does not attempt to support every Docker subcommand or every edge-case flag combination

## License

MIT
