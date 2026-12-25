#!/bin/bash
# backup voice, downloaded once and cached; a failure here only means no backup voice
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
get(){ [ -f "$2" ] && echo "$3  $2" | sha256sum -c --quiet 2>/dev/null && return; curl -fsSL --retry 5 --retry-delay 5 -o "$2" "$1" && echo "$3  $2" | sha256sum -c --quiet || rm -f "$2"; }
get $K/kokoro-v1.0.int8.onnx kokoro-v1.0.int8.onnx 6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb
get $K/voices-v1.0.bin voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d
true
