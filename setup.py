from setuptools import setup, find_packages
import os

# Safely read README.md
def read_readme():
    try:
        with open('README.md', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return ''

setup(
    name="docker-in-docker",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "requests_unixsocket>=0.2.0",
    ],
    entry_points={
        'console_scripts': [
            'docker_in_docker = docker_in_docker.cli:main',
        ],
    },
    author="Domen Tabernik",
    author_email="domen.tabernik@fri.uni-lj.si",
    description="A tool to run Docker commands with automatic path conversion for docker-in-docker run/build.",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/skokec/docker-in-docker",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
    ],
    python_requires=">=3.7",
)
