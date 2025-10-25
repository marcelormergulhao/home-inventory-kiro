"""Setup configuration for home inventory CLI application"""

from setuptools import setup, find_packages
import os

# Read version from environment or use default
version = os.getenv("INVENTORY_VERSION", "0.1.0")

# Read long description from README
def read_readme():
    """Read README.md file for long description"""
    try:
        with open("README.md", "r", encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        return "A command-line interface for managing home inventory items"

setup(
    name="home-inventory-cli",
    version=version,
    author="Home Inventory Team",
    author_email="team@homeinventory.example.com",
    description="A command-line interface for managing home inventory items",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/home-inventory/cli",
    project_urls={
        "Bug Reports": "https://github.com/home-inventory/cli/issues",
        "Source": "https://github.com/home-inventory/cli",
        "Documentation": "https://github.com/home-inventory/cli/wiki",
    },
    packages=find_packages(exclude=["tests", "tests.*"]),
    include_package_data=True,
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Home Automation",
        "Topic :: Office/Business",
        "Topic :: Utilities",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Environment :: Console",
        "Natural Language :: English",
    ],
    keywords="inventory, cli, home, management, organization",
    python_requires=">=3.8",
    install_requires=[
        "click>=8.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "pytest-cov>=4.0.0",
            "pytest-mock>=3.10.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=1.0.0",
            "isort>=5.10.0",
            "pre-commit>=2.20.0",
        ],
        "test": [
            "pytest>=6.0.0",
            "pytest-cov>=4.0.0",
            "pytest-mock>=3.10.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "inventory=src.cli.main:cli",
            "home-inventory=src.cli.main:cli",
        ],
    },
    zip_safe=False,
    platforms=["any"],
)