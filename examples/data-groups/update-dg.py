#!/usr/bin/env python3
# --------------------------------------------------------------------------
# SCRIPT:   update-dg.py
# --------------------------------------------------------------------------
# ABSTRACT: Safely preview, snapshot and apply a SwagWAF data group on a
#     BIG-IP via the iControl REST API. Parses a .conf file (single source of
#     truth), compares it with the live data group, and by default only
#     PREVIEWS. With --apply it snapshots the destination, makes exactly one
#     mutation, reads the result back, compares it, and reports HA sync state.
#     DG name and partition come from the conf header — no hardcoding.
# CREATED:  260518 BY: JN
# UPDATED:  261216 BY: Joe Negron - LogicWizards
# UPDATED:  261230 BY: Joe Negron - LogicWizards
# AGENT:    JN::ADM01.AI-Labs-Toolkit::Copilot-SDK.VSCode::ADM01.QA.SwagWAF
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
#
# USAGE:
#     python3 update-dg.py <bigip-host> <username> [conf-file] [options]
#
#     (no option)       Preview only: validate, read the live group, show the
#                       diff. Nothing is changed. A matching group is a no-op.
#     --apply           Snapshot, apply once, read back, compare, check HA sync.
#     --snapshot-only   Write a snapshot of the live group and stop.
#     --snapshot-dir D  Snapshot directory (default ./dg-snapshots; POSIX mode
#                       0700/0600, Windows protected owner/SYSTEM/admin ACL).
#     --ca-bundle PATH  Trust this CA bundle for the management certificate.
#     --insecure-lab    Disable TLS verification (lab only; prints a warning).
#     --timeout SEC     Per-request timeout (default 30).
#
#     conf-file  Path to the ltm data-group conf file. Defaults to
#                dg_swagwaf_jailbreak_patterns.conf (sibling of this script).
#
#     The password is prompted interactively — never an argument, never logged.
#
# EXIT CODES:
#     0  preview, no-op, or applied and verified     1  invalid input or rejected
#     2  AMBIGUOUS mutation outcome (never retried)  3  readback mismatch
#     4  applied and read back, but HA sync not verified
#
# REQUIREMENTS: Python 3.6+ stdlib only (no pip installs needed).
#
# WARNING: Verified against local mocks only; not yet run against a BIG-IP.
#     - TLS verification is ON by default. Use --ca-bundle for a private CA.
#     - The tool never retries a mutation and never falls back to another
#       transport after an ambiguous failure; it reports and stops.
#     - It does not save the BIG-IP configuration or trigger an HA config-sync.
#     - IP records with route-domain suffixes (%N) are rejected, not guessed.
#     - Snapshots are local files holding the live records; protect them.
# --------------------------------------------------------------------------

import argparse
import getpass
import http.client
import ipaddress
import json
import os
import re
import socket
import ssl
import stat
import sys
import urllib.error
import urllib.request
from base64 import b64encode
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_CONF = Path(__file__).parent / "dg_swagwaf_jailbreak_patterns.conf"
DEFAULT_SNAPSHOT_DIR = Path("dg-snapshots")
COLLECTION_PATH = "/mgmt/tm/ltm/data-group/internal"
SYNC_STATUS_PATH = "/mgmt/tm/cm/sync-status"
HA_SYNC_OK = ("In Sync", "Standalone")
PREVIEW_LIMIT = 20

EXIT_OK, EXIT_INVALID, EXIT_AMBIGUOUS, EXIT_READBACK, EXIT_SYNC = 0, 1, 2, 3, 4


def parse_dg_meta(path):
    """
    Extract partition, DG name, and type from the conf:
      ltm data-group internal /Common/dg_name {
        type string|ip
    Returns: (partition, dg_name, dg_type)
    """
    text = path.read_text()
    header = re.search(r'ltm data-group internal /([\w-]+)/([\S]+)\s*\{', text)
    dg_type = re.search(r'^\s*type\s+(string|ip)\s*$', text, re.MULTILINE)
    if not header:
        raise ValueError(f"Cannot determine DG name/partition from {path}")
    if not dg_type:
        raise ValueError(f"Cannot determine DG type from {path}")
    return header.group(1), header.group(2), dg_type.group(1)


def parse_conf(path):
    """
    Parse an ltm data-group internal conf snippet into REST record dicts.
    Matches quoted keys with quoted or unquoted data values.
    Returns:  [{"name": key, "data": value}, ...]
    """
    quoted = r'((?:\\.|[^"\\])*)'
    pattern = re.compile(
        rf'"{quoted}"\s*\{{\s*data\s+(?:"{quoted}"|([^\s}}]+))\s*\}}',
        re.DOTALL,
    )
    text = path.read_text()
    records_body = re.search(
        r'^\s*records\s*\{(?P<body>.*?)^\s*\}\s*\n\s*type\s+(?:string|ip)\s*$',
        text,
        re.MULTILINE | re.DOTALL,
    )
    if not records_body:
        raise ValueError(f"Cannot isolate records block from {path}")

    body = records_body.group("body")

    def has_unparsed_content(gap):
        return any(
            line.strip() and not line.lstrip().startswith("#")
            for line in gap.splitlines()
        )

    records = []
    position = 0
    for match in pattern.finditer(body):
        if has_unparsed_content(body[position:match.start()]):
            raise ValueError(f"Unparsed content in {path}; refusing destructive replacement")
        name = json.loads(f'"{match.group(1)}"')
        data = (
            json.loads(f'"{match.group(2)}"')
            if match.group(2) is not None
            else match.group(3)
        )
        records.append({"name": name, "data": data})
        position = match.end()
    if not records:
        raise ValueError(f"No records parsed from {path}")
    if has_unparsed_content(body[position:]):
        raise ValueError(f"Unparsed content in {path}; refusing destructive replacement")
    names = [record["name"] for record in records]
    if len(names) != len(set(names)):
        raise ValueError(f"Duplicate record names in {path}; refusing destructive replacement")
    return records


class RestError(Exception):
    """A read failed, or a request failed before it could change anything."""


class AmbiguousOutcome(Exception):
    """A mutating request ended without a definite result; never retry it."""


NAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+$")


def dg_path(partition, name):
    """Return the REST path for one data group; reject names that alter the path."""
    if not NAME_PATTERN.match(partition) or not NAME_PATTERN.match(name):
        raise ValueError(f"Unsafe partition or data group name: {partition}/{name}")
    return f"{COLLECTION_PATH}/~{partition}~{name}"


def canonical_name(name, dg_type):
    """BIG-IP reports host IPs as /32 (/128); compare IP records in that form."""
    if dg_type != "ip":
        return name
    try:
        return str(ipaddress.ip_network(name, strict=True))
    except ValueError:
        return name


def has_control_character(text):
    return any(ord(char) < 32 for char in text)


def validate_records(records, dg_type):
    """Fail closed on unsafe input. Returns {canonical name: data}."""
    desired = {}
    for record in records:
        name, data = record["name"], record["data"]
        if not name:
            raise ValueError("Empty record name")
        if has_control_character(name) or has_control_character(data):
            raise ValueError(f"Control character in record {name!r}")
        if dg_type == "ip":
            try:
                ipaddress.ip_network(name, strict=True)
            except ValueError:
                raise ValueError(
                    f"Record {name!r} is not a host or CIDR address "
                    "(route-domain suffixes are not supported)"
                )
        key = canonical_name(name, dg_type)
        if key in desired:
            raise ValueError(f"Duplicate record {key!r} after normalization")
        desired[key] = data
    return desired


def normalize_live(records, dg_type):
    return {
        canonical_name(record.get("name", ""), dg_type): record.get("data") or ""
        for record in records
    }


def diff_records(live, desired):
    shared = set(live) & set(desired)
    return (
        sorted(set(desired) - set(live)),
        sorted(set(live) - set(desired)),
        sorted(name for name in shared if live[name] != desired[name]),
    )


def show_diff(label, live, desired):
    added, removed, changed = diff_records(live, desired)
    print(f"{label}: +{len(added)} -{len(removed)} ~{len(changed)} "
          f"(current {len(live)} -> intended {len(desired)})")
    groups = (("+", added), ("-", removed), ("~", changed))
    for mark, names in groups:
        for name in names[:PREVIEW_LIMIT]:
            detail = f": {live[name]!r} -> {desired[name]!r}" if mark == "~" else ""
            print(f"  {mark} {name!r}{detail}")
        if len(names) > PREVIEW_LIMIT:
            print(f"  {mark} ... {len(names) - PREVIEW_LIMIT} more")


def _windows_private_snapshot(directory, filename):
    """Create a snapshot file atomically under a verified private Windows ACL."""
    import ctypes
    import msvcrt
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    advapi = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.LocalFree.argtypes = [wintypes.HLOCAL]
    kernel.LocalFree.restype = wintypes.HLOCAL
    kernel.CreateDirectoryW.argtypes = [wintypes.LPCWSTR, wintypes.LPVOID]
    kernel.CreateFileW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
        wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
    ]
    kernel.CreateFileW.restype = wintypes.HANDLE
    advapi.OpenProcessToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
    advapi.GetTokenInformation.argtypes = [
        wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
    ]
    advapi.ConvertSidToStringSidW.argtypes = [wintypes.LPVOID, ctypes.POINTER(wintypes.LPWSTR)]
    advapi.ConvertStringSecurityDescriptorToSecurityDescriptorW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, ctypes.POINTER(wintypes.LPVOID),
        ctypes.POINTER(wintypes.DWORD),
    ]
    advapi.GetNamedSecurityInfoW.argtypes = [
        wintypes.LPWSTR, ctypes.c_int, wintypes.DWORD, ctypes.POINTER(wintypes.LPVOID),
        ctypes.POINTER(wintypes.LPVOID), ctypes.POINTER(wintypes.LPVOID),
        ctypes.POINTER(wintypes.LPVOID), ctypes.POINTER(wintypes.LPVOID),
    ]
    advapi.GetNamedSecurityInfoW.restype = wintypes.DWORD
    advapi.ConvertSecurityDescriptorToStringSecurityDescriptorW.argtypes = [
        wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(wintypes.LPWSTR),
        ctypes.POINTER(wintypes.DWORD),
    ]

    class SecurityAttributes(ctypes.Structure):
        _fields_ = [
            ("length", wintypes.DWORD), ("descriptor", wintypes.LPVOID),
            ("inherit", wintypes.BOOL),
        ]

    def check(result):
        if not result:
            raise ctypes.WinError(ctypes.get_last_error())

    token = wintypes.HANDLE()
    check(advapi.OpenProcessToken(kernel.GetCurrentProcess(), 0x0008, ctypes.byref(token)))
    try:
        needed = wintypes.DWORD()
        advapi.GetTokenInformation(token, 1, None, 0, ctypes.byref(needed))
        if not needed.value:
            raise ctypes.WinError(ctypes.get_last_error())
        data = ctypes.create_string_buffer(needed.value)
        check(advapi.GetTokenInformation(token, 1, data, needed, ctypes.byref(needed)))
        sid_ptr = ctypes.cast(data, ctypes.POINTER(wintypes.LPVOID)).contents
        sid_string = wintypes.LPWSTR()
        check(advapi.ConvertSidToStringSidW(sid_ptr, ctypes.byref(sid_string)))
        try:
            user_sid = sid_string.value
        finally:
            kernel.LocalFree(sid_string)
    finally:
        kernel.CloseHandle(token)

    def descriptor(inheritable):
        flags = "OICI" if inheritable else ""
        sddl = f"O:{user_sid}D:P" + "".join(
            f"(A;{flags};FA;;;{sid})" for sid in (user_sid, "SY", "BA")
        )
        result = wintypes.LPVOID()
        check(advapi.ConvertStringSecurityDescriptorToSecurityDescriptorW(
            sddl, 1, ctypes.byref(result), None
        ))
        return result

    def assert_private(path):
        security = wintypes.LPVOID()
        status = advapi.GetNamedSecurityInfoW(
            str(path), 1, 0x5, None, None, None, None, ctypes.byref(security)
        )
        if status:
            raise ctypes.WinError(status)
        try:
            text = wintypes.LPWSTR()
            check(advapi.ConvertSecurityDescriptorToStringSecurityDescriptorW(
                security, 1, 0x5, ctypes.byref(text), None
            ))
            try:
                sddl = text.value
            finally:
                kernel.LocalFree(text)
        finally:
            kernel.LocalFree(security)
        match = re.fullmatch(r"O:([^D]+)D:P(?:AI|AR)?((?:\([^()]+\))+)", sddl)
        allowed = {user_sid, "SY", "BA", "S-1-5-18", "S-1-5-32-544"}
        if not match or match.group(1) not in allowed:
            raise PermissionError("Snapshot path must have an approved owner and protected DACL")
        for ace in re.findall(r"\(([^()]+)\)", match.group(2)):
            parts = ace.split(";")
            if len(parts) != 6 or parts[0] != "A" or parts[5] not in allowed:
                raise PermissionError("Snapshot path grants access outside the approved local policy")

    directory = Path(os.path.abspath(directory))
    for ancestor in (directory.parent,) + tuple(directory.parent.parents):
        attributes = os.lstat(str(ancestor)).st_file_attributes
        if attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise PermissionError("Snapshot paths containing reparse points are not supported")
    security = descriptor(True)
    try:
        attributes = SecurityAttributes(ctypes.sizeof(SecurityAttributes), security, False)
        if not kernel.CreateDirectoryW(str(directory), ctypes.byref(attributes)):
            error = ctypes.get_last_error()
            if error != 183:
                raise ctypes.WinError(error)
    finally:
        kernel.LocalFree(security)
    if os.lstat(str(directory)).st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise PermissionError("Snapshot directory cannot be a reparse point")
    assert_private(directory)

    target = directory / filename
    security = descriptor(False)
    try:
        attributes = SecurityAttributes(ctypes.sizeof(SecurityAttributes), security, False)
        handle = kernel.CreateFileW(str(target), 0x40000000, 0, ctypes.byref(attributes), 1, 0x80, None)
        if handle == wintypes.HANDLE(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        kernel.LocalFree(security)
    fd = None
    try:
        assert_private(target)
        fd = msvcrt.open_osfhandle(handle, os.O_WRONLY | os.O_BINARY)
        return target, fd
    finally:
        if fd is None:
            kernel.CloseHandle(handle)
            target.unlink()


def write_snapshot(directory, bigip, partition, name, dg_type, live):
    """Write the live records to a new private file; never overwrite."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    filename = f"{partition}~{name}.{stamp}.json"
    document = {
        "snapshotOf": f"/{partition}/{name}",
        "bigip": bigip,
        "capturedAt": stamp,
        "type": dg_type,
        "records": [{"name": key, "data": live[key]} for key in sorted(live)],
    }
    if os.name == "nt":
        target, descriptor = _windows_private_snapshot(directory, filename)
    else:
        directory = Path(directory)
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        target = directory / filename
        descriptor = os.open(str(target), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "w") as handle:
        json.dump(document, handle, indent=2)
        handle.write("\n")
    return target


def parse_sync_status(body):
    try:
        for entry in body["entries"].values():
            return entry["nestedStats"]["entries"]["status"]["description"]
    except (KeyError, TypeError, AttributeError):
        pass
    return None


def decode_body(raw):
    try:
        return json.loads(raw or b"{}")
    except ValueError:
        return {"unparsed": raw[:200].decode("utf-8", "replace")}


def build_context(ca_bundle, insecure):
    if insecure:
        print("WARNING: TLS verification is DISABLED (--insecure-lab).", file=sys.stderr)
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        return context
    return ssl.create_default_context(cafile=ca_bundle) if ca_bundle else ssl.create_default_context()


def rest(bigip, auth_header, method, path, body=None, ctx=None, timeout=30):
    """One iControl REST request. Returns (status_code, body_dict).

    A transport failure of a mutating request raises AmbiguousOutcome because
    the device may or may not have applied it; a read raises RestError.
    """
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f"https://{bigip}{path}", data=data, method=method)
    req.add_header("Authorization", auth_header)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
            return resp.status, decode_body(resp.read())
    except urllib.error.HTTPError as error:
        return error.code, decode_body(error.read())
    except (OSError, socket.timeout, ssl.SSLError, http.client.HTTPException) as error:
        reason = getattr(error, "reason", error)
        if method == "GET":
            raise RestError(f"{method} {path} failed: {reason}")
        raise AmbiguousOutcome(f"{method} {path} ended without a result: {reason}")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="update-dg.py",
        description="Preview, snapshot and apply a SwagWAF data group on a BIG-IP. "
                    "Previews only unless --apply is given.",
    )
    parser.add_argument("bigip", help="BIG-IP management host")
    parser.add_argument("username")
    parser.add_argument("conf", nargs="?", default=str(DEFAULT_CONF),
                        help="ltm data-group conf file (default: jailbreak patterns)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true",
                      help="snapshot, apply once, read back, compare, check HA sync")
    mode.add_argument("--snapshot-only", action="store_true",
                      help="snapshot the live group and stop")
    parser.add_argument("--snapshot-dir", default=str(DEFAULT_SNAPSHOT_DIR))
    tls = parser.add_mutually_exclusive_group()
    tls.add_argument("--ca-bundle", help="CA bundle for the management certificate")
    tls.add_argument("--insecure-lab", action="store_true",
                     help="disable TLS verification (lab only)")
    parser.add_argument("--timeout", type=float, default=30.0)
    return parser


def read_live(call, path, dg_type):
    """Return (exists, {name: data}); refuse a destination of a different type."""
    status, body = call("GET", path)
    if status == 404:
        return False, {}
    if status != 200 or not isinstance(body, dict):
        raise RestError(f"HTTP {status} reading the destination; nothing was changed")
    if body.get("type") != dg_type:
        raise RestError(
            f"Destination type {body.get('type')!r} differs from the conf type "
            f"{dg_type!r}; a data group's type cannot be changed in place"
        )
    return True, normalize_live(body.get("records") or [], dg_type)


def verify_readback(call, path, dg_type, desired):
    try:
        status, body = call("GET", path)
    except RestError as error:
        print(f"READBACK FAILED: {error}. The outcome is unverified.", file=sys.stderr)
        return EXIT_READBACK
    if status != 200 or not isinstance(body, dict) or body.get("type") != dg_type:
        print(f"READBACK FAILED: HTTP {status}. The outcome is unverified.", file=sys.stderr)
        return EXIT_READBACK
    after = normalize_live(body.get("records") or [], dg_type)
    if after != desired:
        show_diff("READBACK MISMATCH (live vs intended)", after, desired)
        return EXIT_READBACK
    print(f"READBACK OK: {len(after)} records match the intended content")
    return EXIT_OK


def check_ha_sync(call):
    try:
        status, body = call("GET", SYNC_STATUS_PATH)
        sync = parse_sync_status(body) if status == 200 else None
    except RestError:
        sync = None
    if sync in HA_SYNC_OK:
        print(f"SYNC OK: {sync}")
        return EXIT_OK
    print(f"SYNC NOT VERIFIED: {sync or 'status unavailable'}. This tool does not "
          "trigger config-sync or save the configuration.", file=sys.stderr)
    return EXIT_SYNC


def execute(call, args, target):
    partition, name, dg_type, path, desired = target
    exists, live = read_live(call, path, dg_type)

    if args.snapshot_only:
        if not exists:
            print("ERROR: the destination does not exist; nothing to snapshot", file=sys.stderr)
            return EXIT_INVALID
        try:
            snapshot = write_snapshot(args.snapshot_dir, args.bigip, partition, name, dg_type, live)
        except OSError as error:
            print(f"ERROR: snapshot failed ({error}); the destination is unchanged", file=sys.stderr)
            return EXIT_INVALID
        print(f"SNAPSHOT {snapshot}")
        return EXIT_OK

    show_diff(f"PREVIEW /{partition}/{name} ({'update' if exists else 'create'})", live, desired)
    if exists and live == desired:
        print("NO-OP: the destination already matches; nothing to apply")
        return EXIT_OK
    if not args.apply:
        print("PREVIEW ONLY: nothing was changed. Re-run with --apply to snapshot and apply.")
        return EXIT_OK

    snapshot = None
    if exists:
        try:
            snapshot = write_snapshot(args.snapshot_dir, args.bigip, partition, name, dg_type, live)
        except OSError as error:
            print(f"ERROR: snapshot failed ({error}); the destination is unchanged", file=sys.stderr)
            return EXIT_INVALID
        print(f"SNAPSHOT {snapshot}")
    else:
        print("SNAPSHOT none: the destination does not exist (rollback is deleting it)")

    payload = {
        "name": name,
        "partition": partition,
        "type": dg_type,
        "records": [{"name": key, "data": desired[key]} for key in sorted(desired)],
    }
    method, endpoint = ("PUT", path) if exists else ("POST", COLLECTION_PATH)
    try:
        status, response = call(method, endpoint, payload)
    except AmbiguousOutcome as error:
        print(f"AMBIGUOUS: {error}. Not retried; read the live group before acting. "
              f"Snapshot: {snapshot or 'none'}", file=sys.stderr)
        return EXIT_AMBIGUOUS
    if status >= 500:
        print(f"AMBIGUOUS: HTTP {status} from the device; the change may be partly applied. "
              f"Not retried. Snapshot: {snapshot or 'none'}", file=sys.stderr)
        return EXIT_AMBIGUOUS
    if not 200 <= status < 300:
        print(f"ERROR: the device rejected the change (HTTP {status}); this request did not "
              f"modify the destination.\n{json.dumps(response, indent=2)[:600]}", file=sys.stderr)
        return EXIT_INVALID
    print(f"APPLIED via {method} (HTTP {status}): {len(desired)} records")

    outcome = verify_readback(call, path, dg_type, desired)
    if outcome != EXIT_OK:
        return outcome
    return check_ha_sync(call)


def main(argv=None, prompt=getpass.getpass):
    args = build_parser().parse_args(argv)
    conf = Path(args.conf)
    try:
        partition, name, dg_type = parse_dg_meta(conf)
        path = dg_path(partition, name)
        desired = validate_records(parse_conf(conf), dg_type)
        context = build_context(args.ca_bundle, args.insecure_lab)
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return EXIT_INVALID

    print(f"Validated {len(desired)} records from {conf.name} ({name}, {dg_type})")
    password = prompt(f"BIG-IP password for {args.username}@{args.bigip}: ")
    auth = "Basic " + b64encode(f"{args.username}:{password}".encode()).decode()

    def call(method, request_path, body=None):
        return rest(args.bigip, auth, method, request_path, body, context, args.timeout)

    try:
        return execute(call, args, (partition, name, dg_type, path, desired))
    except RestError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return EXIT_INVALID


if __name__ == "__main__":
    sys.exit(main())
