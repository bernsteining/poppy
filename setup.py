"""poppy setup."""

import setuptools

with open("README.md", "r") as fh:
    long_description = fh.read()

setuptools.setup(
    name="poppy",
    version="0.0.1",
    author="poppy sankoh",
    description=("""Reading crafting interpreters and coding it in Python."""),
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://gitea.tfnux.org/bernstein/poppy/",
    packages=setuptools.find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.12",
    install_requires=[
        "rich",
    ],
    entry_points={
        "console_scripts": ["poppy=poppy.main:main"],
    },
)
