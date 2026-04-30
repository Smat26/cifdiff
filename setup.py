from setuptools import setup, find_packages

setup(
    name="cifdiff",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "deepdiff>=6.3.0",
        "gemmi>=0.6.3",
        "click>=8.1.0",
    ],
    entry_points={
        'console_scripts': [
            'cifdiff=cifdiff.cli:main',
        ],
    },
    author="Ahsan",
    description="A tool to intelligently compare mmCIF files",
    python_requires=">=3.6",
)
