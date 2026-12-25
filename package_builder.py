"""Run a model-authored generator in the project environment and check its outputs."""
import ast
import io
import re
import shlex
import stat
from pathlib import PurePosixPath
from zipfile import ZipFile

from office_tools import make_package


def generator_source(reply):
    blocks = re.findall(r"(?m)^[ \t]*\x60{3}(?:python3?|py)?[ \t]*\r?\n(.*?)^[ \t]*\x60{3}[ \t]*\r?$", reply, re.I | re.S)
    source = max(blocks, key=len) if blocks else reply.strip()
    tree = ast.parse(source)
    if not tree.body:
        raise ValueError("The generator was empty")
    return source


def unpack_checked(data):
    with ZipFile(io.BytesIO(data)) as archive:
        entries = [entry for entry in archive.infolist() if not entry.is_dir()]
        if len(entries) > 1000 or sum(info.file_size for info in entries) > 128 * 1024 * 1024:
            raise ValueError("Generated package exceeds the in-memory validation limit")
        for item in entries:
            name = PurePosixPath(item.filename)
            if (name.is_absolute() or ".." in name.parts or "\\" in item.filename or
                    not name.name or stat.S_ISLNK(item.external_attr >> 16) or item.flag_bits & 1):
                raise ValueError("Invalid member path, symlink or encrypted file")
        if len({entry.filename.casefold() for entry in entries}) != len(entries):
            raise ValueError("Conflicting archive member names")
        members = {entry.filename: archive.read(entry) for entry in entries}
    return members


def generated_files(data):
    """Accept a single wrapping archive only when it was created in our fresh output directory."""
    members = unpack_checked(data)
    nested = [key for key in members if key.lower().endswith(".zip")]
    if len(nested) == 1:
        inner = unpack_checked(members[nested[0]])
        if len(members) == 1:
            members = inner
        else:
            # A generator may package the exact tree it just wrote as a second copy.
            standalone = {name:content for name,content in members.items() if name != nested[0]}
            if inner != standalone:
                raise ValueError("Nested archive conflicts with individual outputs. Supply only the final files.")
            members = standalone
    if not members:
        raise ValueError("No deliverable was created under the specified output directory")
    if any(filename.lower().endswith(".zip") for filename in members):
        raise ValueError("Use one level of individual deliverables, without nested ZIPs")
    return members


async def run_generator(session, script, destination, output_dir):
    """The remote file system owns the inputs, scratch program, and generated package."""
    result = await session.exec(shlex.join(["python3", script, output_dir]), timeout_sec=110)
    if result.get("exit_code") != 0:
        raise ValueError("Generation failed. " + (result.get("output") or "")[-1600:])
    pack = """
from pathlib import Path
import sys, zipfile
folder = Path(sys.argv[1])
with zipfile.ZipFile(sys.argv[2], 'w', compression=zipfile.ZIP_DEFLATED) as package:
    for item in sorted(folder.rglob('*')):
        if item.is_file() and not item.is_symlink() and item.resolve().is_relative_to(folder.resolve()):
            package.write(item, item.relative_to(folder).as_posix())
"""
    result = await session.exec(shlex.join(["python3", "-c", pack, output_dir, destination]),
                                timeout_sec=45)
    if result.get("exit_code") != 0:
        raise ValueError("Packaging failed. " + (result.get("output") or "")[-600:])
    members = generated_files(await session.read_file(destination))
    return members, make_package(members.items())
