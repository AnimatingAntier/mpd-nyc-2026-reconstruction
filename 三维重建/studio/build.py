"""Usage: blender -b --factory-startup -P build.py -- <stage ID> [another stage ID...]."""
from pathlib import Path
import sys,os,importlib
DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(DIR));sys.dont_write_bytecode=True
from rig import *
import registry
args=sys.argv[sys.argv.index('--')+1:]
for name in args:
    if name not in registry.STAGES:raise KeyError(name)
    mod,fn=registry.STAGES[name]
    run=getattr(importlib.import_module(mod),fn)
    run()
