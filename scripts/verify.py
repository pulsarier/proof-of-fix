"""Self-service replay for reviewed packages, without access to original verdicts."""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from replay import digest, replay


def inspect_package(path):
    if path.is_symlink() or not path.is_dir():
        raise ValueError("Expected a regular package directory")
    if any(p.is_symlink() or getattr(p, "is_junction", lambda: False)() for p in path.rglob("*")):
        raise ValueError("Links are unsupported")
    if any(p.name == "report.json" for p in path.rglob("*")):
        raise ValueError("Withhold report.json from blind input")
    return digest(path)


def inventory(root):
    folders = sorted(root.iterdir())
    if not folders:
        raise ValueError("No packages")
    return {p.name: inspect_package(p) for p in folders}


def verify(root, manifest):
    if inventory(root) != manifest:
        raise ValueError("Package inventory changed")

    def check(name):
        folder = root / name
        result = replay(folder)
        if result["hashes"] != manifest[name]:
            raise ValueError("Package changed during replay")
        return dict(verdict=result["verdict"], runs=result["runs"], preflight=result["preflight"],
                    original_verdict=result["original_verdict"], contract_review=result["contract_review"])

    with ThreadPoolExecutor(max_workers=3) as pool:
        result = dict(zip(manifest, pool.map(check, manifest)))
    if inventory(root) != manifest:
        raise ValueError("Package inventory changed during replay")
    return result


def serve(root, manifest):
    """Expose one fixed tool and accept no paths or commands from the agent."""
    tool = dict(name="replay_reviewed_packages",
                description="Run all reviewed packages and return observations and verdicts.",
                inputSchema={"type": "object", "properties": {}, "additionalProperties": False})
    cache = None
    for line in sys.stdin:
        message = json.loads(line)
        if "id" not in message:
            continue
        reply = dict(jsonrpc="2.0", id=message["id"])
        method = message.get("method")
        params = message.get("params", {})
        if method == "initialize":
            reply["result"] = dict(protocolVersion=params["protocolVersion"], capabilities={"tools": {}},
                                   serverInfo={"name": "proof-of-fix", "version": "0.2.0"})
        elif method == "tools/list":
            reply["result"] = {"tools": [tool]}
        elif method == "ping":
            reply["result"] = {}
        elif (method == "tools/call" and params.get("name") == tool["name"]
              and params.get("arguments", {}) == {}):
            if cache is None:
                cache = verify(root, manifest)
            reply["result"] = dict(content=[dict(type="text", text=json.dumps(cache))])
        else:
            reply["error"] = dict(code=-32601, message="Unsupported request")
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("inventory", "run", "serve"))
    parser.add_argument("root", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        root = args.root.resolve(strict=True)
        if args.mode == "inventory":
            with args.manifest.open("x", encoding="utf8") as stream:
                json.dump(inventory(root), stream, indent=2)
        else:
            manifest = json.loads(args.manifest.read_text(encoding="utf8"))
            if args.mode == "serve":
                serve(root, manifest)
            else:
                print(json.dumps(verify(root, manifest), indent=2))
    except (KeyError, ValueError, TypeError, OSError) as error:
        parser.error(str(error))

