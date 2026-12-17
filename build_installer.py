r"""把 .output/PolyFlix 编译成 Windows 安装包（Inno Setup）。

用法：
    python build_installer.py

输出：
    .output/PolyFlix-v<版本号>-setup.exe           ← 安装包
    .output/PolyFlix-v<版本号>-setup.exe.sha256    ← SHA-256 校验文件

前提：
    1. 先运行 build_exe.py 生成 .output/PolyFlix/
    2. 本机装了 Inno Setup 6 或 7

编译成功后会清理 .output/PolyFlix 中间目录，仅保留安装包与校验文件。

Inno Setup 路径自动探测顺序：
    - 环境变量 INNO_SETUP_ISCC（可手动指定 ISCC.exe 全路径）
    - 命令行第一个参数（python build_installer.py "D:\...\ISCC.exe"）
    - 常见安装目录（Program Files / Program Files (x86) 下的 Inno Setup 6/7）
"""
import hashlib
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION_FILE = os.path.join(HERE, "VERSION")
ISS_FILE = os.path.join(HERE, "installer.iss")
OUT_DIR = os.path.join(HERE, ".output")
SRC_DIR = os.path.join(OUT_DIR, "PolyFlix")


def read_version():
    with open(VERSION_FILE, "r", encoding="utf-8") as f:
        return f.read().strip()


def find_iscc():
    """按优先级找到 ISCC.exe，返回路径或 None。"""
    # 1) 命令行参数
    if len(sys.argv) > 1 and sys.argv[1].lower().endswith("iscc.exe"):
        return sys.argv[1]
    # 2) 环境变量
    env = os.environ.get("INNO_SETUP_ISCC", "").strip()
    if env and os.path.isfile(env):
        return env
    # 3) 常见安装目录
    pf = [os.environ.get("ProgramFiles", r"C:\Program Files"),
          os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")]
    for base in pf:
        for name in ("Inno Setup 7", "Inno Setup 6"):
            candidate = os.path.join(base, name, "ISCC.exe")
            if os.path.isfile(candidate):
                return candidate
    return None


def file_sha256(path):
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            sha.update(chunk)
    return sha.hexdigest()


def main():
    if not os.path.isfile(os.path.join(SRC_DIR, "PolyFlix.exe")):
        print("[错误] 找不到 .output/PolyFlix/PolyFlix.exe")
        print("       请先运行 build_exe.py 完成打包。")
        sys.exit(1)

    iscc = find_iscc()
    if not iscc:
        print("[错误] 找不到 Inno Setup 编译器 ISCC.exe。")
        print("       请安装 Inno Setup 6/7，或：")
        print('       set INNO_SETUP_ISCC="D:\\...\\ISCC.exe"')
        print('       或：python build_installer.py "D:\\...\\ISCC.exe"')
        sys.exit(1)

    version = read_version()
    setup_name = f"PolyFlix-v{version}-setup.exe"
    setup_path = os.path.join(OUT_DIR, setup_name)
    sha_path = setup_path + ".sha256"

    cmd = [iscc, f"/dAppVersion={version}", ISS_FILE]
    print("正在编译安装包…")
    print(">", " ".join(cmd), "\n")
    ret = subprocess.run(cmd, cwd=HERE)
    if ret.returncode != 0:
        print("\n[失败] Inno Setup 编译出错，请看上方日志。")
        sys.exit(1)
    if not os.path.isfile(setup_path):
        print(f"\n[失败] 编译返回成功，但没找到产物：{setup_path}")
        print("       请检查 installer.iss 里的 OutputDir / OutputBaseFilename。")
        sys.exit(1)

    digest = file_sha256(setup_path)
    with open(sha_path, "w", encoding="utf-8") as f:
        f.write(f"{digest}  {setup_name}\n")

    # 安装包已生成，清理 PyInstaller 中间目录，.output 仅保留安装包与校验文件
    shutil.rmtree(SRC_DIR, ignore_errors=True)

    print("\n============================================")
    print("  [OK] 安装包已生成")
    print(f"    {setup_path}")
    print(f"    {sha_path}")
    print(f"    SHA-256: {digest}")
    print("============================================")
    print("\n安装后：")
    print("  - 桌面 / 开始菜单快捷方式名为「影藏」")
    print("  - 程序文件仍为 PolyFlix.exe，装在 PolyFlix 目录")
    print("  - 可在「设置 → 应用」里正常卸载")


if __name__ == "__main__":
    main()
