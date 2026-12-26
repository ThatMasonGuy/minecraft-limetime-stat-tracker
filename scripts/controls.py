"""Extra controls on prepared games. These results never count as release batch reports."""

import argparse
import os
from pathlib import Path
import socket
import tempfile
import time

from gameplay import NAME, exercise, launch, sha, wait_for, send
from matrix import profile, runtime_pin
from runtime import WORK


def installation(selector, game, release):
    kind, pins, jar = profile(selector, release)
    if game not in pins:
        raise ValueError(f"{selector} does not cover {game}")
    return runtime_pin(kind, pins[game]), jar


def stock_login(folder, game, eula, loader, jar, after_loader, count):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    with launch(folder / "server", game, "server", loader, port, jar, eula) as (server, log):
        wait_for(server, log, "Done (")
        if jar is None and any((folder / "server/mods").glob("*.jar")):
            raise RuntimeError("Expected an empty native loader mods folder")
        if after_loader:
            with launch(folder / "client", game, "client", loader, port, jar, eula) as (client, _):
                wait_for(server, log, NAME + " joined the game", peer=client)
                time.sleep(5)
            wait_for(server, log, NAME + " left the game")
        for index in range(count):
            start = log.stat().st_size
            place = folder / f"stock-{index}"
            with launch(place, game, "client", None, port, None, eula) as (stock, out):
                if any((place / "mods").iterdir()):
                    raise RuntimeError("Stock client must have no mods")
                deadline = time.monotonic() + 150
                while NAME + " joined the game" not in log.read_bytes()[start:].decode(errors="replace"):
                    if (stock.poll() is not None or server.poll() is not None or time.monotonic() >= deadline
                            or b"Client disconnected with reason" in out.read_bytes()):
                        raise RuntimeError(f"Vanilla login {index + 1} failed. Inspect {log} and {out}")
                    time.sleep(.25)
                time.sleep(4)
                send(server, "list")
                wait_for(server, log, "players online: " + NAME, 15, start)
                if b"Sent world identity to " in log.read_bytes()[start:]:
                    raise RuntimeError("Unexpected mod packet sent to a stock client")
                print(game, "VANILLA_JOIN_PASS", index + 1, flush=True)
            wait_for(server, log, NAME + " left the game", 30, start)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("selector")
    cli.add_argument("game")
    cli.add_argument("--release", action="store_true")
    cli.add_argument("--switch-to", help="Second loader selector for reconnecting to a vanilla server")
    cli.add_argument("--clean", action="store_true", help="Leave the native server mods directory empty")
    cli.add_argument("--after-loader", action="store_true", help="Join once with the selected loader before stock")
    cli.add_argument("--count", type=int, default=1, help="Number of required consecutive unmodified client logins")
    cli.add_argument("--eula", type=Path, default=os.environ.get("LST_EULA"), required="LST_EULA" not in os.environ)
    args = cli.parse_args()
    loader, jar = installation(args.selector, args.game, args.release)
    if args.clean and loader == "fabric":
        cli.error("The empty loader control requires Forge or NeoForge. Fabric uses Fabric API.")
    if args.count < 1 or (args.switch_to and (args.clean or args.after_loader or args.count != 1)):
        cli.error("Use a positive login count. Run the loader switch separately.")
    folder = Path(tempfile.mkdtemp(dir=WORK, prefix="control-"))
    print(folder, args.game, loader, "empty" if args.clean else sha(jar), flush=True)
    if args.switch_to:
        second = installation(args.switch_to, args.game, args.release)
        if loader == second[0]:
            cli.error("Choose the different loader for the second client")
        print("Reconnect", second[0], sha(second[1]), flush=True)
        exercise(folder, args.game, jar, args.eula, loader, vanilla=True, restart=True, reconnect=second)
        print("LOADER_SWITCH_PASS", args.game)
    else:
        stock_login(folder, args.game, args.eula, loader, None if args.clean else jar, args.after_loader, args.count)


if __name__ == "__main__":
    main()
