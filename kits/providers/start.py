import sys
sys.dont_write_bytecode = not sys.pycache_prefix  # where Python keeps compiled code apart, as on macOS, ask.py is compiled once, and each ask holds 3 MB less
import ask
ask.starts()
