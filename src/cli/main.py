"""Main CLI entry point for home inventory application"""

import click


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Home Inventory Management CLI

    A simple command-line tool for managing household inventory items.
    """
    pass


if __name__ == "__main__":
    cli()
