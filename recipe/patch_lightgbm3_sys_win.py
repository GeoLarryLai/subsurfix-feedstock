# cargo puts OUT_DIR in build/<crate>/<hash>; lightgbm3-sys hands that path to xcopy,
# which reads the "/<hash>" part as a switch. Use backslashes on Windows.
import glob
import os

home = os.environ.get("CARGO_HOME") or os.path.join(os.path.expanduser("~"), ".cargo")
hits = glob.glob(os.path.join(home, "registry", "src", "*", "lightgbm3-sys-1.0.11", "build.rs"))
assert hits, "lightgbm3-sys build.rs not found under " + home
old = '                    lgbm_root.to_str().unwrap(),\n                ])\n                .status()\n        } else {'
new = '                    lgbm_root.to_str().unwrap().replace("/", "\\\\").as_str(),\n                ])\n                .status()\n        } else {'
for path in hits:
    with open(path) as f:
        text = f.read()
    assert old in text, "unexpected lightgbm3-sys build.rs layout"
    with open(path, "w") as f:
        f.write(text.replace(old, new))
