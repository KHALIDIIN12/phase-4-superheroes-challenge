#!/usr/bin/env python3

from app import app


def start_debugger():
    """Start an interactive debugger inside the app context."""
    with app.app_context():
        import ipdb; ipdb.set_trace()


if __name__ == '__main__':
    start_debugger()