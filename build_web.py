import os
import zipfile
import tarfile

def build_web_archives():
    src_dir = os.path.dirname(os.path.abspath(__file__))
    web_dir = os.path.join(src_dir, "build", "web")
    os.makedirs(web_dir, exist_ok=True)

    apk_path = os.path.join(web_dir, "soulbattlecreator.apk")
    tar_path = os.path.join(web_dir, "soulbattlecreator.tar.gz")

    exclude_dirs = {"build", "__pycache__", ".git", ".vscode", ".idea"}
    exclude_exts = {".pyc", ".pyo", ".tmp"}

    files_to_pack = []
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        for fname in files:
            if any(fname.endswith(ext) for ext in exclude_exts):
                continue
            full_path = os.path.join(root, fname)
            rel_path = os.path.relpath(full_path, src_dir).replace("\\", "/")
            arc_name = f"assets/{rel_path}"
            files_to_pack.append((full_path, arc_name))

    apk_tmp = apk_path + ".tmp"
    tar_tmp = tar_path + ".tmp"

    with zipfile.ZipFile(apk_tmp, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for full_path, arc_name in files_to_pack:
            zf.write(full_path, arcname=arc_name)

    with tarfile.open(tar_tmp, "w:gz") as tf:
        for full_path, arc_name in files_to_pack:
            tf.add(full_path, arcname=arc_name)

    os.replace(apk_tmp, apk_path)
    os.replace(tar_tmp, tar_path)
    print(f"Packed {len(files_to_pack)} files into build/web/soulbattlecreator.apk and .tar.gz")

if __name__ == "__main__":
    build_web_archives()
