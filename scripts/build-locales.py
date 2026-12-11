#!/usr/bin/env python3
"""Compatibility entry point: use the unified bilingual site build."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('build-site.py')),run_name='__main__')
