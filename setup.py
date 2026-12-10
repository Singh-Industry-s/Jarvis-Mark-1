from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [
        line.strip()
        for line in fh
        if line.strip() and not line.strip().startswith("#")
    ]

setup(
    name="jarvis-ultimate-edition",
    version="1.1.0",
    author="Prabhnoor Singh",
    description="JARVIS Ultimate Edition — Low-latency multilingual desktop voice assistant",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Singh-Industry-s/Jarvis-Mark-1",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: MacOS",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: POSIX :: Linux",
    ],
    python_requires=">=3.10",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "jarvis=MAIN_JARVIS_SOFTWARE.jarvisgui:main",
        ],
    },
)
