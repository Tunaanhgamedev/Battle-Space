"""Stage an isolated Godot project for Web and Android without changing desktop imports."""
from pathlib import Path
import base64
import hashlib
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PRESETS = """[preset.0]
name="Web"
platform="Web"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter="battle/planet0.res,battle/planet1.res,battle/planet2.res,battle/planet3.res"
export_path="../web/index.html"

[preset.0.options]
variant/extensions_support=false
variant/thread_support=false
vram_texture_compression/for_desktop=true
vram_texture_compression/for_mobile=true
html/canvas_resize_policy=2
html/head_include="<script src='web_spatial.js'></script>"

[preset.1]
name="Android"
platform="Android"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
export_path="../battle-space.apk"

[preset.1.options]
gradle_build/use_gradle_build=false
architectures/armeabi-v7a=true
architectures/arm64-v8a=true
architectures/x86=false
architectures/x86_64=false
package/unique_name="org.battlespace.titans"
package/name="Battle Space"
package/signed=true
"""


def stage_web_scripts(dest):
    """Ship one versioned-together script and module, with no startup fetch."""
    tools = ROOT / "tools"
    wasm = base64.b64encode((tools / "web_motion.wasm").read_bytes()).decode("ascii")
    script = (tools / "web_spatial.js").read_text(encoding="utf-8")
    (dest / "web_spatial.js").write_text(
        f'const battleWasmBlob = "{wasm}";\n' + script, encoding="utf-8")


def stage_web_maps(project, web):
    # Avoid keeping Terra in the base pack while a different world is active.
    settings = []
    for i in range(4):
        src = project / "battle" / f"planet{i}.res"
        digest = hashlib.sha256(src.read_bytes()).hexdigest()
        settings.append(f'planet{i}="{digest}"\n')
        shutil.copyfile(src, web / f"planet{i}-{digest}.res")
    return "".join(settings)


def stage():
    work = ROOT / ".range_work"
    work.mkdir(exist_ok=True)
    dest = Path(tempfile.mkdtemp(prefix="portable-", dir=work))
    project = dest / "game"
    shutil.copytree(ROOT / "game", project, ignore=shutil.ignore_patterns(
        ".godot", ".git*", "battle_spatial.*", "export_presets.cfg", "*.apk", "*.pck",
        "insignia.svg", "insignia.svg.import"))
    for subdir in ("portraits", "titans", "pairs", "expansion"):
        for path in (project / "assets" / subdir).rglob("*.png.import"):
            data = path.read_text(encoding="utf-8")
            data = re.sub(r"(?m)^process/size_limit=(\d+)$",
                          lambda m: f"process/size_limit={min(int(m[1]) or 256, 256)}", data)
            path.write_text(data, encoding="utf-8")
    cfg = project / "project.godot"
    data = cfg.read_text(encoding="utf-8")
    key = "textures/vram_compression/import_etc2_astc"
    if key not in data:
        data = data.replace("[rendering]", f"[rendering]\n{key}=true")
    (dest / "web").mkdir()
    stage_web_scripts(dest / "web")
    data += "\n[battle]\n" + stage_web_maps(project, dest / "web")
    cfg.write_text(data, encoding="utf-8")
    (project / "export_presets.cfg").write_text(PRESETS, encoding="utf-8")
    return project


if __name__ == "__main__":
    print(stage())
