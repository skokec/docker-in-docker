import os
from .mount_config import get_mount_points, convert_to_host_path


def _to_absolute_path(path):
    """Convert relative filesystem paths to absolute ones."""
    if not path:
        return path
    expanded = os.path.expanduser(path)
    if os.path.isabs(expanded):
        return expanded
    return os.path.abspath(expanded)


def _looks_like_path(value):
    """Heuristic to distinguish host paths from Docker named volumes."""
    if not value:
        return False
    expanded = os.path.expanduser(value)
    return (
        expanded.startswith("/")
        or expanded.startswith("./")
        or expanded.startswith("../")
        or expanded in {".", ".."}
        or value.startswith("~/")
    )


def _convert_host_path(path, mount_points):
    if not _looks_like_path(path):
        return path
    return convert_to_host_path(_to_absolute_path(path), mount_points)


def _convert_volume_arg(volume_str, mount_points):
    """Convert host source path in -v/--volume arguments."""
    parts = volume_str.split(':')
    if len(parts) >= 2 and _looks_like_path(parts[0]):
        parts[0] = _convert_host_path(parts[0], mount_points)
    return ':'.join(parts)


def _parse_mount_spec(mount_str):
    if mount_str.startswith('--mount='):
        return mount_str.split('=', 1)[1], True
    return mount_str, False


def _convert_mount_arg(mount_str, mount_points):
    """Convert source/src in --mount specs when they are bind mounts."""
    raw_spec, inline = _parse_mount_spec(mount_str)
    parts = raw_spec.split(',')
    entries = []
    mount_type = None
    for part in parts:
        if '=' in part:
            key, value = part.split('=', 1)
            if key == 'type':
                mount_type = value
            entries.append((key, value))
        else:
            entries.append((part, None))

    if mount_type == 'bind':
        converted = []
        for key, value in entries:
            if key in {'source', 'src'} and value is not None:
                converted.append(f"{key}={_convert_host_path(value, mount_points)}")
            elif value is None:
                converted.append(key)
            else:
                converted.append(f"{key}={value}")
        converted_spec = ','.join(converted)
    else:
        converted_spec = raw_spec

    return f"--mount={converted_spec}" if inline else converted_spec


def _needs_value(arg):
    return arg in {'-v', '--volume', '-f', '--file', '--mount'}


def _convert_build_args(subcommand_args, mount_points):
    converted = []
    i = 0
    last_positional_index = None
    while i < len(subcommand_args):
        arg = subcommand_args[i]
        if arg in {'-f', '--file'}:
            converted.append(arg)
            if i + 1 < len(subcommand_args):
                i += 1
                converted.append(_convert_host_path(subcommand_args[i], mount_points))
        elif arg.startswith('--file='):
            _, value = arg.split('=', 1)
            converted.append(f"--file={_convert_host_path(value, mount_points)}")
        else:
            converted.append(arg)
            if not arg.startswith('-'):
                last_positional_index = len(converted) - 1
        i += 1

    if last_positional_index is not None:
        converted[last_positional_index] = _convert_host_path(converted[last_positional_index], mount_points)
    return converted


def _convert_run_like_args(subcommand_args, mount_points):
    converted = []
    i = 0
    while i < len(subcommand_args):
        arg = subcommand_args[i]
        if arg in {'-v', '--volume'}:
            converted.append(arg)
            if i + 1 < len(subcommand_args):
                i += 1
                converted.append(_convert_volume_arg(subcommand_args[i], mount_points))
        elif arg == '--mount':
            converted.append(arg)
            if i + 1 < len(subcommand_args):
                i += 1
                converted.append(_convert_mount_arg(subcommand_args[i], mount_points))
        elif arg.startswith('--mount='):
            converted.append(_convert_mount_arg(arg, mount_points))
        else:
            converted.append(arg)
        i += 1
    return converted


def _convert_command_args(command_args, mount_points):
    if not command_args:
        return command_args

    subcommand = command_args[0]
    remainder = command_args[1:]

    if subcommand in {'run', 'create'}:
        return [subcommand] + _convert_run_like_args(remainder, mount_points)

    if subcommand == 'build':
        return [subcommand] + _convert_build_args(remainder, mount_points)

    return command_args


def run_docker_command(command_args):
    """Run a docker command after converting relevant host-side paths."""
    mount_points = get_mount_points()
    converted_args = _convert_command_args(command_args, mount_points)
    print('Calling: docker', ' '.join(converted_args))
    os.execvp('docker', ['docker'] + converted_args)
