"""
Fixes AndroidManifest.xml and apktool.yml to make a clean standalone APK
"""

import re
from pathlib import Path

manifest_path = Path("build/aliencreeps_decompiled/AndroidManifest.xml")
with open(manifest_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Clean split attributes
content = re.sub(r'\s+android:requiredSplitTypes="[^"]*"', '', content)
content = re.sub(r'\s+android:splitTypes="[^"]*"', '', content)

# 2. Change package name to .mod for conflict-free dual install
content = re.sub(
    r'package="com\.outplayentertainment\.aliencreeps"',
    r'package="com.outplayentertainment.aliencreeps.mod"',
    content
)

# 3. Update permissions and authorities to match .mod
content = re.sub(
    r'android:name="com\.outplayentertainment\.aliencreeps\.permission\.C2D_MESSAGE"',
    r'android:name="com.outplayentertainment.aliencreeps.mod.permission.C2D_MESSAGE"',
    content
)
content = re.sub(
    r'android:name="com\.outplayentertainment\.aliencreeps\.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"',
    r'android:name="com.outplayentertainment.aliencreeps.mod.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"',
    content
)
content = re.sub(
    r'android:authorities="com\.outplayentertainment\.aliencreeps\.',
    r'android:authorities="com.outplayentertainment.aliencreeps.mod.',
    content
)

# 4. Remove broken @null meta-data and Play Store split metadata
content = re.sub(r'\s*<meta-data[^>]*android:resource="@null"[^>]*/>\s*', '\n', content)
content = re.sub(r'\s*<meta-data[^>]*com\.android\.vending\.splits\.required[^>]*/>\s*', '\n', content)
content = re.sub(r'\s*<meta-data[^>]*com\.android\.vending\.splits"[^>]*/>\s*', '\n', content)

# 5. Ensure native libs extract cleanly on Android 11+ devices
content = content.replace('android:extractNativeLibs="false"', 'android:extractNativeLibs="true"')

with open(manifest_path, "w", encoding="utf-8") as f:
    f.write(content)

print("[+] AndroidManifest.xml successfully prepared for standalone .mod build.")
