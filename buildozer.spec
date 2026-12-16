[app]
title = JENI & JARVIS AI
package.name = jenijarvis
package.domain = org.boss.ai
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0
requirements = python3,kivy==2.3.0,requests,urllib3,chardet,idna,certifi,gtts,edge-tts,aiohttp,pyjnius,android
orientation = portrait
fullscreen = 0

android.permissions = INTERNET,ACCESS_NETWORK_STATE,RECORD_AUDIO,CALL_PHONE,ANSWER_PHONE_CALLS,READ_PHONE_STATE,READ_CONTACTS,CAMERA,FLASHLIGHT,WAKE_LOCK

android.api = 33
android.minapi = 21
android.ndk = 25b
android.build_tools = 34.0.0
android.accept_sdk_license = True
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
