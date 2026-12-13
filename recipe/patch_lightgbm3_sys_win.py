# lightgbm3-sys 1.0.11 fixes for Windows builds.
# 1) cargo puts OUT_DIR in build/<crate>/<hash>; the crate hands that path to xcopy,
#    which reads the "/<hash>" part as a switch. Use backslashes.
# 2) nanoarrow is built next to the static library but is not part of it; link it.
import glob
import os

home = os.environ.get("CARGO_HOME") or os.path.join(os.path.expanduser("~"), ".cargo")
hits = glob.glob(os.path.join(home, "registry", "src", "*", "lightgbm3-sys-1.0.11", "build.rs"))
assert hits, "lightgbm3-sys build.rs not found under " + home
old1 = '                    lgbm_root.to_str().unwrap(),\n                ])\n                .status()\n        } else {'
new1 = '                    lgbm_root.to_str().unwrap().replace("/", "\\\\").as_str(),\n                ])\n                .status()\n        } else {'
old2 = '    println!("cargo:rustc-link-search={}", out_path.join("lib").display());\n'
snippet = '''    if target.contains("windows") {
        // nanoarrow is built next to the static library but is not part of it
        fn find_nanoarrow(dir: &Path) -> Option<PathBuf> {
            for entry in std::fs::read_dir(dir).ok()? {
                let p = entry.ok()?.path();
                if p.is_dir() {
                    if let Some(f) = find_nanoarrow(&p) {
                        return Some(f);
                    }
                } else if p.file_name().map_or(false, |n| n == "nanoarrow_static.lib") {
                    return Some(p);
                }
            }
            None
        }
        if let Some(f) = find_nanoarrow(&dst) {
            println!("cargo:rustc-link-search=native={}", f.parent().unwrap().display());
            println!("cargo:rustc-link-lib=static=nanoarrow_static");
        }
    }
'''
for path in hits:
    with open(path) as f:
        text = f.read()
    assert old1 in text and old2 in text, "unexpected lightgbm3-sys build.rs layout"
    text = text.replace(old1, new1).replace(old2, snippet + old2)
    with open(path, "w") as f:
        f.write(text)
