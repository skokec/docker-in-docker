import unittest

from docker_in_docker import docker_utils


class DockerUtilsTests(unittest.TestCase):
    def setUp(self):
        self.mounts = [
            {'Source': '/host/project', 'Destination': '/workspace', 'Type': 'bind', 'RW': True},
            {'Source': '/host/project/src', 'Destination': '/workspace/src', 'Type': 'bind', 'RW': True},
        ]

    def test_volume_source_path_is_converted(self):
        self.assertEqual(
            docker_utils._convert_volume_arg('/workspace/data:/data:ro', self.mounts),
            '/host/project/data:/data:ro',
        )

    def test_named_volume_is_not_treated_as_path(self):
        self.assertEqual(
            docker_utils._convert_volume_arg('cache:/data', self.mounts),
            'cache:/data',
        )

    def test_mount_inline_syntax_is_converted(self):
        self.assertEqual(
            docker_utils._convert_mount_arg('--mount=type=bind,src=/workspace/src,target=/src', self.mounts),
            '--mount=type=bind,src=/host/project/src,target=/src',
        )

    def test_build_context_and_dockerfile_are_converted(self):
        self.assertEqual(
            docker_utils._convert_command_args(['build', '-f', '/workspace/Dockerfile', '/workspace'], self.mounts),
            ['build', '-f', '/host/project/Dockerfile', '/host/project'],
        )

    def test_run_workdir_is_not_rewritten(self):
        self.assertEqual(
            docker_utils._convert_command_args(['run', '-w', '/app', 'image'], self.mounts),
            ['run', '-w', '/app', 'image'],
        )


if __name__ == '__main__':
    unittest.main()
