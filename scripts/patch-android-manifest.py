import pathlib
import re

# 1. Raise minSdkVersion to at least 26 (Android 8.0) for Health Connect / @capgo/capacitor-health
vars_path = pathlib.Path("android/variables.gradle")
if vars_path.exists():
    vars_text = vars_path.read_text(encoding="utf-8")
    updated_vars, count = re.subn(
        r"(minSdkVersion\s*=\s*)(\d+)",
        lambda m: m.group(1) + str(max(26, int(m.group(2)))),
        vars_text,
    )
    if count:
        vars_path.write_text(updated_vars, encoding="utf-8")
        print(f"Updated minSdkVersion to at least 26 in {vars_path}.")
    else:
        print(f"minSdkVersion line not found in {vars_path}.")
else:
    print(f"Warning: {vars_path} not found.")

# 2. Add Health Connect permissions (core + extended including Respiratory Rate), camera, queries, and rationale intents
manifest_path = pathlib.Path("android/app/src/main/AndroidManifest.xml")
content = manifest_path.read_text(encoding="utf-8")

permissions = [
    "android.permission.CAMERA",
    "android.permission.RECORD_AUDIO",
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.health.READ_STEPS",
    "android.permission.health.READ_DISTANCE",
    "android.permission.health.READ_ACTIVE_CALORIES_BURNED",
    "android.permission.health.READ_HEART_RATE",
    "android.permission.health.READ_RESTING_HEART_RATE",
    "android.permission.health.READ_HEART_RATE_VARIABILITY",
    "android.permission.health.READ_RESPIRATORY_RATE",
    "android.permission.health.READ_SLEEP",
    "android.permission.health.READ_OXYGEN_SATURATION",
]

perm_lines = []
for p in permissions:
    if p not in content:
        perm_lines.append(f'    <uses-permission android:name="{p}" />')

if perm_lines:
    content = content.replace("<application", "\n".join(perm_lines) + "\n\n    <application", 1)

queries_block = """    <queries>
        <package android:name="com.google.android.apps.healthdata" />
        <intent>
            <action android:name="androidx.health.ACTION_SHOW_PERMISSIONS_RATIONALE" />
        </intent>
    </queries>"""

if "com.google.android.apps.healthdata" not in content:
    content = content.replace("<application", queries_block + "\n\n    <application", 1)

intent_block = """
            <intent-filter>
                <action android:name="androidx.health.ACTION_SHOW_PERMISSIONS_RATIONALE" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.intent.action.VIEW_PERMISSION_USAGE" />
                <category android:name="android.intent.category.HEALTH_PERMISSIONS" />
            </intent-filter>
"""

if "ACTION_SHOW_PERMISSIONS_RATIONALE" not in content.split("<application", 1)[-1]:
    content = content.replace("</activity>", intent_block + "        </activity>", 1)


# 3. Register disciplineos://sync deep-link for instant Rank OS -> Discipline OS sync
deeplink_intent = """
            <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="disciplineos" android:host="sync" />
            </intent-filter>
"""
if 'android:scheme="disciplineos"' not in content:
    content = content.replace("</activity>", deeplink_intent + "        </activity>", 1)

manifest_path.write_text(content, encoding="utf-8")
print("Patched AndroidManifest.xml with Health Connect core+extended permissions (incl. Respiratory Rate), camera, queries, and rationale intents.")
