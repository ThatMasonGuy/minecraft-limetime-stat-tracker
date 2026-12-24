"""Exercise a packaged tracker over loopback with disposable game and user directories."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
import uuid
import zipfile

from runtime import ROOT, WORK, WINDOWS, fabric, java_for, native_paths, wanted

JUMP = "minecraft:custom:minecraft:jump"
ADV = "minecraft:story/mine_stone"
NAME = "StatTest"
PLAYER = uuid.UUID(bytes=hashlib.md5(f"OfflinePlayer:{NAME}".encode()).digest(), version=3)


def probe(folder, game, intermediary, mixin, forge=False):
    source = (ROOT / "scripts/probe/ClientInput.java").read_text()
    if forge and fabric(game)["java_version"] == "17":
        # SRG names in installed Forge 46 through 49. Only the test probe uses
        # literal names here. The production mixins use their generated refmap.
        for field, mapped in {"tick": "m_91398_", "stop": "m_91395_", "getConnection": "m_91403_",
                              "sendCommand": "m_246623_", "options": "f_91066_", "keyJump": "f_92089_",
                              "setDown": "m_7249_"}.items():
            source = source.replace(f'"{field}"', f'"{mapped}"')
    elif intermediary:
        for field, mapped in {"net.minecraft.client.Minecraft": "net.minecraft.class_310", "tick": "method_1574",
                              "stop": "method_1592", "getConnection": "method_1562", "sendCommand": "method_45730",
                              "options": "field_1690", "keyJump": "field_1903",
                              "setDown": "method_23481"}.items():
            source = source.replace(f'"{field}"', f'"{mapped}"')
    (folder / "ClientInput.java").write_text(source)
    subprocess.run([java_for(game).with_name("javac.exe" if WINDOWS else "javac"), "-proc:none", "--release", "17",
                    "-cp", mixin, "-d", ".", "ClientInput.java"], cwd=folder, check=True)
    with zipfile.ZipFile(folder / "mods/lst-input.jar", "w") as jar:
        if forge:
            jar.writestr("META-INF/MANIFEST.MF", "Manifest-Version: 1.0\nMixinConfigs: input.mixins.json\n\n")
        jar.write(folder / "lstprobe/ClientInput.class", "lstprobe/ClientInput.class")
        jar.writestr("pack.mcmeta", json.dumps({"pack": {"pack_format": 18, "description": "Input probe"}}))
        for name in ["mods.toml", "neoforge.mods.toml"]:
            jar.writestr("META-INF/" + name, """modLoader="lowcodefml"
loaderVersion="[1,)"
license="LGPL-3.0-or-later"
[[mods]]
modId="lst_input"
version="1.0"
displayName="LST test input"
[[mixins]]
config="input.mixins.json"
""")
        jar.writestr("fabric.mod.json", json.dumps(dict(schemaVersion=1, id="lst_input", version="1.0",
                                                        environment="client", mixins=["input.mixins.json"])))
        jar.writestr("input.mixins.json", json.dumps(dict(required=True, minVersion="0.8", package="lstprobe",
                      compatibilityLevel="JAVA_17", client=["ClientInput"], injectors=dict(defaultRequire=1))))


def stop_probe(folder, game, pin, install):
    _, paths, _ = native_paths(install, game, pin, True)
    bus = "net.minecraftforge.common.MinecraftForge.EVENT_BUS" if pin == "51.0.33" else "ServerStoppedEvent.BUS"
    source = (ROOT / "scripts/probe/StopWatcher.java").read_text()
    if pin == "59.0.5":
        # This pin's GUI closes Forge's private watcher, but nogui omits it.
        source = source.replace("FileWatcher.defaultInstance().stop()", "net.minecraftforge.fml.config.ConfigTracker.INSTANCE.forceUnload()")
    (folder / "StopWatcher.java").write_text(source.replace("EVENT_BUS", bus))
    args = ["-proc:none", "--release", "21", "-cp", os.pathsep.join(paths), "-d", ".", "StopWatcher.java"]
    (folder / "javac.args").write_text("\n".join(json.dumps(arg) for arg in args))
    subprocess.run([java_for(game).with_name("javac.exe" if WINDOWS else "javac"), "@javac.args"],
                   cwd=folder, timeout=90, check=True)
    with zipfile.ZipFile(folder / "mods/lst-shutdown.jar", "w") as jar:
        jar.write(folder / "lstshutdown/StopWatcher.class", "lstshutdown/StopWatcher.class")
        jar.writestr("META-INF/mods.toml", """modLoader="javafml"
loaderVersion="[51,)"
license="LGPL-3.0-or-later"
[[mods]]
modId="lst_shutdown"
version="1.0"
displayName="Disposable server shutdown"
displayTest="IGNORE_ALL_VERSION"
""")
        jar.writestr("pack.mcmeta", json.dumps({"pack": {"description": "Shutdown test", "pack_format": 48,
                       "supported_formats": [34, 88], "min_format": [34, 0], "max_format": [88, 0]}}))


def command(folder, game, side, loader, port):
    raw = WORK / "vanilla" / game
    info = json.loads((raw / "game.json").read_bytes())
    main = info["mainClass"]
    paths, jvm, replaced, extra = [], [], set(), []
    if loader and loader != "fabric":
        forge = loader.startswith("forge-")
        pin = loader.removeprefix("forge-")
        install = WORK / ("forge" if forge else "installed") / game
        libs = install / "libraries"
        if side == "server":
            shutil.copytree(libs, folder / "libraries", copy_function=os.link)
            args = "win_args.txt" if WINDOWS else "unix_args.txt"
            if forge:
                if pin in ("51.0.33", "59.0.5") and any((folder / "mods").glob("*.jar")):
                    stop_probe(folder, game, pin, install)
                coord = f"{game}-{pin}"
                shim = f"forge-{coord}-shim.jar"
                if (install / shim).is_file():
                    shutil.copyfile(install / shim, folder / shim)
                    if game == "1.20.3":
                        return ["-jar", shim, "nogui"]
                return [f"@libraries/net/minecraftforge/forge/{coord}/{args}", "nogui"]
            return [f"@libraries/net/neoforged/neoforge/{pin}/{args}", "nogui"]
        meta, paths, replaced = native_paths(install, game, pin, forge)
        main, extra = meta["mainClass"], meta["arguments"]["game"]
        jvm = [arg.replace("$"+"{library_directory}", str(libs)).replace("$"+"{classpath_separator}", os.pathsep)
               .replace("$"+"{version_name}", game + "-client") for arg in meta["arguments"]["jvm"]]
        if forge and game == "1.20.3":
            jvm.append(f"-DlibraryDirectory={libs}")
        probe(folder, game, False, next(p for p in paths if Path(p).name.startswith(("mixin-", "sponge-mixin-"))), forge)
    if loader == "fabric":
        meta = json.loads((WORK / f"fabric/{game}/{side}.json").read_bytes())
        if meta["loader"] != fabric(game)["loader_version"]:
            raise ValueError("Wrong Fabric Loader version")
        api = fabric(game)["fabric_api_version"]
        shutil.copy(WORK / f"fabric/net/fabricmc/fabric-api/fabric-api/{api}/fabric-api-{api}.jar", folder / "mods")
        main, paths = meta["main"], meta["libs"]
        # Match launcher inheritance. Fabric Loader supplies newer ASM modules.
        for path in paths:
            *group, module, _, _ = Path(path).relative_to(WORK / "fabric").parts
            replaced.add((".".join(group), module))
        if side == "client":
            probe(folder, game, game.startswith("1."), next(p for p in paths if Path(p).name.startswith(("mixin-", "sponge-mixin-"))))
    if side == "server":
        if loader is None:
            return ["-jar", raw / f"{game}-server.jar", "nogui"]
        paths.append(str(raw / f"{game}-server.jar"))
        return ["-cp", os.pathsep.join(paths), main, "nogui"]
    paths.extend(str(WORK / "mc-libs" / lib["downloads"]["artifact"]["path"]) for lib in info["libraries"]
                 if wanted(lib) and tuple(lib["name"].split(":")[:2]) not in replaced)
    paths.append(str(raw / f"{game}-client.jar"))
    (folder / "options.txt").write_text("""version:3955
onboardAccessibility:false
pauseOnLostFocus:false
enableVsync:false
soundCategory_master:0.0
maxFps:30
renderDistance:2
mipmapLevels:0
""")
    # Inherit Mojang's unconditional client stack setting on all launch paths.
    # The Windows HotSpot default can fault in native shader work on 26.3.
    shadow = "-XX:StackShadowPages="
    for arg in info["arguments"]["jvm"]:
        if isinstance(arg, str) and arg.startswith(shadow):
            if not arg.removeprefix(shadow).isdecimal() or any(x.startswith(shadow) and x != arg for x in jvm):
                raise ValueError(f"Invalid or conflicting StackShadowPages for {game}")
            if arg not in jvm:
                jvm.append(arg)
    if game.startswith("26."):
        jvm += ["--enable-native-access=ALL-UNNAMED", "--add-exports", "java.base/jdk.internal.misc=ALL-UNNAMED"]
    return [*jvm, "-cp", os.pathsep.join(paths), main, *extra, "--version", game, "--gameDir", folder, "--assetsDir",
            WORK / "assets", "--assetIndex", info["assetIndex"]["id"], "--accessToken", "0", "--username", NAME,
            "--uuid", PLAYER.hex, "--width", "520", "--height", "320", "--quickPlayMultiplayer", f"127.0.0.1:{port}"]


def server_config(folder, port, eula):
    if "eula=true" not in eula.read_text().splitlines():
        raise ValueError("Supply the accepted test server EULA")
    shutil.copyfile(eula, folder / "eula.txt")
    (folder / "whitelist.json").write_text(json.dumps([dict(name=NAME, uuid=str(PLAYER))]))
    (folder / "server.properties").write_text(f"""server-ip=127.0.0.1
server-port={port}
level-name=lstworld
online-mode=false
enforce-secure-profile=false
white-list=true
difficulty=peaceful
spawn-protection=0
view-distance=3
simulation-distance=3
sync-chunk-writes=false
level-type=minecraft:flat
generate-structures=false
""" + 'generator-settings={"layers":[{"block":"minecraft:bedrock","height":1},{"block":"minecraft:grass_block","height":1}],"biome":"minecraft:plains"}\n')


def sha(file):
    return hashlib.sha512(file.read_bytes()).hexdigest()


def wait_for(process, log, marker, seconds=180, offset=0, peer=None):
    deadline = time.monotonic() + seconds
    while process.poll() is None and time.monotonic() < deadline:
        if peer is not None and peer.poll() is not None:
            raise RuntimeError(f"Client exited before join, see {log.parent.parent}")
        if marker in log.read_bytes()[offset:].decode(errors="replace"):
            return
        time.sleep(.25)
    raise RuntimeError(f"Missing {marker!r}, exit={process.poll()}, see {log}")


def send(process, line):
    process.stdin.write((line + "\n").encode())
    process.stdin.flush()


@contextlib.contextmanager
def launch(folder, game, side, loader, port, jar, eula):
    mods = folder / "mods"
    mods.mkdir(parents=True)
    home = folder.parent / "data"
    home.mkdir(exist_ok=True)
    if side == "server":
        server_config(folder, port, eula)
    if loader and jar is not None:
        staged = Path(shutil.copy(jar, mods))
        if sha(staged) != sha(jar):
            raise ValueError("Staging changed the mod")
    args = command(folder, game, side, loader, port)
    # Use an argfile for long installed client classpaths on Windows.
    (folder / "launch.args").write_text("\n".join('"' + str(x).replace("\\", "\\\\") + '"' for x in args))
    env = {k: v for k, v in os.environ.items()
           if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS", "CLASSPATH")}
    # Parallel clients may unpack different builds of the same native library.
    # Give every game JVM its own extraction path, including on shared CI workers.
    temp = folder / "tmp"
    natives = temp / "natives"
    natives.mkdir(parents=True)
    env.update(APPDATA=str(home), XDG_DATA_HOME=str(home), HOME=str(home),
               XDG_CACHE_HOME=str(temp), TMP=str(temp), TEMP=str(temp), TMPDIR=str(temp))
    log = folder / "console.log"
    with log.open("wb") as output:
        process = subprocess.Popen([java_for(game), "-Xmx2G", "-XX:ActiveProcessorCount=4", f"-Duser.home={home}",
                                    f"-Djava.io.tmpdir={temp}", f"-Dorg.lwjgl.system.SharedLibraryExtractPath={natives}",
                                    "-Dlst.input=true", *(args if side == "server" else ["@launch.args"])], cwd=folder, stdin=subprocess.PIPE,
                                   stdout=output, stderr=subprocess.STDOUT, env=env)
        try:
            yield process, log
            if side == "server":
                send(process, "stop")
            elif loader:
                (folder / "quit").touch()
            else:
                # Only a connection control. No probe is installed in the stock client.
                process.terminate()
            if process.wait(timeout=60) and (loader or side == "server"):
                raise RuntimeError(f"Unclean exit from {folder}")
            if (mods / "lst-shutdown.jar").exists() and b"LST_TEST_WATCHER_STOPPED" not in log.read_bytes():
                raise RuntimeError(f"Missing server stopped event in {folder}")
            if loader and jar is not None and sha(staged) != sha(jar):
                raise ValueError("Mod changed while running")
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            process.stdin.close()


def check_data(folder, world):
    [profile] = (folder / "data").glob("*/*/profiles/*/totals.json")
    if profile.parent.name != f"uuid-{PLAYER}":
        raise RuntimeError(f"Wrong profile {profile.parent}")

    def read(name):
        return json.loads((profile.parent / f"{name}.json").read_bytes())
    totals, snapshots = read("totals"), read("snapshots")
    worlds, earned = read("world_stats"), read("advancements")
    [key] = snapshots
    if (not key.endswith(":" + world) or totals.get(JUMP) != 1 or snapshots[key].get(JUMP) != 1
            or worlds[key]["stats"].get(JUMP) != 1 or earned.get(key, []).count(ADV) != 1
            or any("recipes/" in a for a in earned[key])
            or any(k.endswith((":time_since_death", ":time_since_rest")) for k in totals)):
        raise RuntimeError(f"Unexpected tracking results in {profile} ({key}, jumps={totals.get(JUMP)})")
    return key


def verify_server_save(folder):
    # Compare to the independent vanilla save, including an actual unlocked recipe.
    world = folder / "server/lstworld"
    [stats] = world.glob(f"**/stats/{PLAYER}.json")
    [adv] = world.glob(f"**/advancements/{PLAYER}.json")
    earned = json.loads(adv.read_bytes())
    if (json.loads(stats.read_bytes())["stats"]["minecraft:custom"].get("minecraft:jump") != 1
            or not earned[ADV]["done"] or not any("recipes/" in k and v["done"] for k, v in earned.items())):
        raise RuntimeError(f"Expected one jump, Stone Age and a recipe in {world}")


def check_permission(server, log):
    # Run through Brigadier as the actual online player. The console remains
    # the feedback destination, so no client permission or probe is assumed.
    identity = "LifetimeStatTracker identity: lstworld (lstworld)"
    start = log.stat().st_size
    send(server, f"execute as {NAME} run lstserver identity")
    send(server, "list")
    wait_for(server, log, "players online: " + NAME, 15, start)
    denied = log.read_bytes()[start:].decode(errors="replace")
    if identity in denied or not any(text in denied for text in (
            "requires server operator access", "Unknown or incomplete command",
            "Unknown command", "Incorrect argument for command", "permission")):
        raise RuntimeError(f"Missing non-operator rejection in {log}")
    start = log.stat().st_size
    send(server, "op " + NAME)
    send(server, f"execute as {NAME} run lstserver identity")
    wait_for(server, log, identity, 15, start)
    send(server, "deop " + NAME)
    print("LST_OPERATOR_PASS", flush=True)


def exercise(folder, game, jar, eula, loader="fabric", vanilla=False, restart=False, stock=False, server_only=False,
             reconnect=None):
    with socket.socket() as port_socket:
        port_socket.bind(("127.0.0.1", 0))
        port = port_socket.getsockname()[1]
    world = "aggregate" if vanilla else "lstworld"
    print(game, loader, folder, jar.name, sha(jar), flush=True)
    with launch(folder / "server", game, "server", None if vanilla else loader, port, jar, eula) as (server, log):
        wait_for(server, log, "Done (")
        if not vanilla:
            send(server, "lstserver identity")
            wait_for(server, log, "LifetimeStatTracker identity: lstworld (lstworld)", 10)
        if server_only:
            return
        for attempt in range(1 + int(restart) + int(stock)):
            stock_client = stock and attempt == 1 + int(restart)
            client = folder / ("stock" if stock_client else "restart" if attempt else "client")
            start = log.stat().st_size
            active, file = reconnect if attempt and reconnect else (loader, jar)
            with launch(client, game, "client", None if stock_client else active, port, file, eula) as (p, out):
                wait_for(server, log, NAME + " joined the game", offset=start, peer=p)
                if stock_client:
                    time.sleep(4)
                    send(server, "list")
                    wait_for(server, log, "players online: " + NAME, 10, start)
                    print(game, "VANILLA_JOIN_PASS")
                    continue
                wait_for(p, out, "Requested stats (join-delayed)", 45)
                if not vanilla:
                    wait_for(p, out, "Server world identity received: lstworld", 15)
                time.sleep(3)
                if not vanilla and not attempt and loader.startswith("forge-"):
                    check_permission(server, log)
                if not attempt:
                    send(server, f"advancement grant {NAME} only {ADV}")
                    send(server, f"give {NAME} minecraft:oak_log")
                    (client / "jump").touch()
                    wait_for(p, out, "LST_INPUT_JUMP", 10)
                    wait_for(p, out, "Current World Handle: server:", 10)
                    wait_for(p, out, "Lifetime Stats", 10)
                wait_for(p, out, "Requested stats (periodic)", 35)
                time.sleep(2)
                if vanilla and "Requested server world identity (" in out.read_text(errors="replace"):
                    raise RuntimeError("Unexpected identity request on a stock connection")
                key = check_data(folder, world)
                print(game, "reconnect" if attempt else "jump", key, flush=True)
            wait_for(server, log, NAME + " left the game", 30, start)
    check_data(folder, world)
    verify_server_save(folder)
    print(game, "LST_GAMEPLAY_PASS", world, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game")
    parser.add_argument("jar", type=Path)
    native = parser.add_mutually_exclusive_group()
    native.add_argument("--forge", help="Pinned installed Forge version")
    native.add_argument("--neo", help="Pinned installed NeoForge version")
    parser.add_argument("--vanilla", action="store_true", help="Use an unmodified server")
    parser.add_argument("--restart", action="store_true")
    parser.add_argument("--stock", action="store_true", help="Also connect a vanilla client")
    parser.add_argument("--eula", type=Path, default=os.environ.get("LST_EULA"), required="LST_EULA" not in os.environ)
    args = parser.parse_args()
    exercise(Path(tempfile.mkdtemp(dir=WORK, prefix="check-")), args.game, args.jar, args.eula,
             loader=f"forge-{args.forge}" if args.forge else args.neo or "fabric", vanilla=args.vanilla, restart=args.restart, stock=args.stock)
