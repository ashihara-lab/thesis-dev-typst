"""Create a minimal, deterministic local VSIX with stdlib only."""
from pathlib import Path
import json
import os
import zipfile
from xml.sax.saxutils import escape

SOURCE = (Path(__file__).absolute() if os.name == "nt" else Path(__file__).resolve()).parent / "build-buttons"
ID = "ashihara-lab.thesis-build-buttons"
FILES = ("package.json", "extension.js", "README.md")


def package():
    return json.loads((SOURCE / "package.json").read_text(encoding="utf-8"))


def build(target):
    p = package()
    if p["publisher"] + "." + p["name"] != ID or p.get("dependencies"):
        raise RuntimeError("Unexpected local build-button identity or dependencies")
    version = escape(p["version"], {'"': '&quot;'})
    manifest = f"""<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011" xmlns:d="http://schemas.microsoft.com/developer/vsx-schema-design/2011">
  <Metadata>
    <Identity Language="en-US" Id="thesis-build-buttons" Version="{version}" Publisher="ashihara-lab" />
    <DisplayName>Thesis Build Buttons</DisplayName>
    <Description xml:space="preserve">Local locked thesis build tasks.</Description>
    <Tags>typst</Tags><Categories>Other</Categories>
    <GalleryFlags>Public</GalleryFlags>
    <Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.149.0" /></Properties>
  </Metadata>
  <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code" /></Installation>
  <Dependencies />
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true" />
    <Asset Type="Microsoft.VisualStudio.Services.Content.Details" Path="extension/README.md" Addressable="true" />
  </Assets>
</PackageManifest>"""
    types = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="json" ContentType="application/json"/>
<Default Extension="js" ContentType="application/javascript"/>
<Default Extension="md" ContentType="text/markdown"/>
<Default Extension="vsixmanifest" ContentType="text/xml"/>
</Types>"""
    entries = {"extension.vsixmanifest": manifest.encode(),
               "[Content_Types].xml": types.encode()}
    entries.update({"extension/" + name: (SOURCE / name).read_bytes() for name in FILES})
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)


def verify_installed(root):
    # VS Code may add __metadata to the manifest during installation.
    actual = json.loads((root / "package.json").read_text(encoding="utf-8"))
    actual.pop("__metadata", None)
    if actual != package():
        raise RuntimeError("Local button manifest differs from repository source")
    for name in FILES[1:]:
        if (root / name).read_bytes() != (SOURCE / name).read_bytes():
            raise RuntimeError(f"Local button file differs from repository source: {name}")
