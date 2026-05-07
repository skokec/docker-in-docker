import os
import re


CONTAINER_ID_RE = re.compile(r'[0-9a-f]{64}')
DOCKER_SOCKET = 'http+unix://%2Fvar%2Frun%2Fdocker.sock'


def _candidate_container_ids():
    candidates = []

    hostname = os.environ.get('HOSTNAME', '').strip()
    if CONTAINER_ID_RE.fullmatch(hostname):
        candidates.append(hostname)

    try:
        with open('/proc/self/cgroup', 'r', encoding='utf-8') as f:
            for line in f:
                for token in reversed(line.strip().split('/')):
                    if CONTAINER_ID_RE.fullmatch(token):
                        candidates.append(token)
    except FileNotFoundError:
        pass

    seen = set()
    ordered = []
    for item in candidates:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered


def get_mount_points():
    """Return mounts of the current container by querying the Docker API."""
    try:
        import requests_unixsocket
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            'Missing dependency requests_unixsocket. Install the package requirements first.'
        ) from exc

    session = requests_unixsocket.Session()

    for container_id in _candidate_container_ids():
        response = session.get(f'{DOCKER_SOCKET}/containers/{container_id}/json')
        if response.status_code != 200:
            continue

        container_data = response.json()
        return [
            {
                'Source': mount['Source'],
                'Destination': mount['Destination'],
                'Type': mount['Type'],
                'RW': bool(mount['RW']),
            }
            for mount in container_data.get('Mounts', [])
        ]

    raise RuntimeError(
        'Could not determine current container mount points. '
        'This tool expects to run inside a Docker container with /var/run/docker.sock mounted.'
    )


def convert_to_host_path(container_path, mount_points):
    """Convert a path visible inside this container into the corresponding host path."""
    best_match = None
    for mount in mount_points:
        destination = mount['Destination']
        if container_path == destination or container_path.startswith(destination.rstrip('/') + '/'):
            if best_match is None or len(destination) > len(best_match['Destination']):
                best_match = mount

    if best_match is None:
        return container_path

    suffix = container_path[len(best_match['Destination']):]
    return best_match['Source'] + suffix
