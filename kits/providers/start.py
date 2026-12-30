import sys
sys.dont_write_bytecode = not sys.pycache_prefix  # with a place apart for compiled code, as on macOS, each ask holds 3 MB less
import ask
ask.starts()
