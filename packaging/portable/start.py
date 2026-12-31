"""Starts the local save server and opens the game in the default browser (Windows / Mac)."""
import os
import runpy
import socket
import sys
import threading
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)


def free_port():
    for port in range(8001, 8051):
        with socket.socket() as probe:
            if probe.connect_ex(("127.0.0.1", port)) != 0:
                return port
    sys.exit("No free port between 8001 and 8050.")


port = free_port()
url = "http://localhost:%d/index.html" % port
print("Mare Nostrum 1600: %s" % url)
print("Keep this window open while you play. EXIT in the game (or closing this window) stops it.")
timer = threading.Timer(1.0, webbrowser.open, [url])
timer.daemon = True
timer.start()
sys.argv = ["mn1600-server.py", "--dir", GAME, "--port", str(port),
            "--data", os.path.join(os.path.expanduser("~"), ".marenostrum-hd")]
runpy.run_path(os.path.join(HERE, "mn1600-server.py"), run_name="__main__")
