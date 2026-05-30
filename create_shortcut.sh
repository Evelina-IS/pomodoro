#!/bin/bash
# 🍅 创建番茄钟桌面快捷方式

APP_NAME="番茄钟.app"
DESKTOP_PATH="$HOME/Desktop/$APP_NAME"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/pomodoro_timer.py"

# 如果已存在，先删除
if [ -e "$DESKTOP_PATH" ]; then
    rm -rf "$DESKTOP_PATH"
fi

# 创建 .app 目录结构
mkdir -p "$DESKTOP_PATH/Contents/MacOS"
mkdir -p "$DESKTOP_PATH/Contents/Resources"

# 创建启动脚本 (在app内)
cat > "$DESKTOP_PATH/Contents/MacOS/launcher.sh" << LAUNCHER_EOF
#!/bin/bash
cd "$SCRIPT_DIR"
/usr/bin/python3 "$PYTHON_SCRIPT" &
LAUNCHER_EOF

chmod +x "$DESKTOP_PATH/Contents/MacOS/launcher.sh"

# 创建 Info.plist
cat > "$DESKTOP_PATH/Contents/Info.plist" << PLIST_EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple Computer//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>launcher.sh</string>
    <key>CFBundleName</key>
    <string>🍅 番茄钟</string>
    <key>CFBundleDisplayName</key>
    <string>🍅 番茄钟</string>
    <key>CFBundleIdentifier</key>
    <string>com.pomodoro.kawaii</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0</string>
    <key>CFBundleIconFile</key>
    <string>app_icon</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.10</string>
    <key>LSBackgroundOnly</key>
    <false/>
    <key>LSUIElement</key>
    <false/>
</dict>
</plist>
PLIST_EOF

# 生成一个可爱的番茄图标 (使用sips转换成icns)
# 创建一个简单的番茄图标PNG
PYTHON_CREATE_ICON=$(cat << 'PYEOF'
import subprocess
import os

icon_dir = os.path.expanduser("~/Desktop/番茄钟.app/Contents/Resources")

# 使用 Python 的 tkinter 创建一个简单的图标
# 或者直接用 sips 创建一个彩色方块作为占位图标

# 创建一个简单的1x1像素PNG作为基础，然后用更大的画布画番茄
# 这里我们用一个简单的方法：创建一个带文字的临时图片
# macOS 会使用默认应用图标如果没有icns文件
# 所以我们创建一个小脚本来生成图标

# 尝试用 PIL 如果可用的话
try:
    from PIL import Image, ImageDraw
    img = Image.new('RGBA', (256, 256), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    # 画番茄身体
    draw.ellipse([30, 50, 226, 240], fill='#FF6B6B', outline='#FF4444', width=4)
    # 腮红
    draw.ellipse([55, 130, 95, 160], fill='#FFB5C2')
    draw.ellipse([161, 130, 201, 160], fill='#FFB5C2')
    # 眼睛
    draw.ellipse([75, 85, 110, 120], fill='white', outline='#5C4B51', width=3)
    draw.ellipse([146, 85, 181, 120], fill='white', outline='#5C4B51', width=3)
    draw.ellipse([85, 95, 100, 110], fill='#5C4B51')
    draw.ellipse([156, 95, 171, 110], fill='#5C4B51')
    # 嘴
    draw.arc([95, 125, 161, 170], start=0, end=180, fill='white', width=3)
    # 叶子
    draw.ellipse([110, 20, 160, 60], fill='#C1F0D0', outline='#88CC99', width=2)

    png_path = os.path.join(icon_dir, "app_icon.png")
    img.save(png_path, "PNG")
    print("Icon created with PIL")
except ImportError:
    print("PIL not available, skipping icon generation")
    # 如果没有PIL，尝试用sips生成一个简单的图标
    pass

PYEOF
)

python3 -c "$PYTHON_CREATE_ICON" 2>/dev/null || true

# 如果有PNG，转换成icns
if [ -f "$DESKTOP_PATH/Contents/Resources/app_icon.png" ]; then
    # 创建iconset目录
    mkdir -p "$DESKTOP_PATH/Contents/Resources/app_icon.iconset"
    sips -z 16 16   "$DESKTOP_PATH/Contents/Resources/app_icon.png" --out "$DESKTOP_PATH/Contents/Resources/app_icon.iconset/icon_16x16.png" 2>/dev/null
    sips -z 32 32   "$DESKTOP_PATH/Contents/Resources/app_icon.png" --out "$DESKTOP_PATH/Contents/Resources/app_icon.iconset/icon_16x16@2x.png" 2>/dev/null
    sips -z 32 32   "$DESKTOP_PATH/Contents/Resources/app_icon.png" --out "$DESKTOP_PATH/Contents/Resources/app_icon.iconset/icon_32x32.png" 2>/dev/null
    sips -z 64 64   "$DESKTOP_PATH/Contents/Resources/app_icon.png" --out "$DESKTOP_PATH/Contents/Resources/app_icon.iconset/icon_32x32@2x.png" 2>/dev/null
    sips -z 128 128 "$DESKTOP_PATH/Contents/Resources/app_icon.png" --out "$DESKTOP_PATH/Contents/Resources/app_icon.iconset/icon_128x128.png" 2>/dev/null
    sips -z 256 256 "$DESKTOP_PATH/Contents/Resources/app_icon.png" --out "$DESKTOP_PATH/Contents/Resources/app_icon.iconset/icon_128x128@2x.png" 2>/dev/null
    sips -z 256 256 "$DESKTOP_PATH/Contents/Resources/app_icon.png" --out "$DESKTOP_PATH/Contents/Resources/app_icon.iconset/icon_256x256.png" 2>/dev/null
    sips -z 512 512 "$DESKTOP_PATH/Contents/Resources/app_icon.png" --out "$DESKTOP_PATH/Contents/Resources/app_icon.iconset/icon_256x256@2x.png" 2>/dev/null
    iconutil -c icns "$DESKTOP_PATH/Contents/Resources/app_icon.iconset" -o "$DESKTOP_PATH/Contents/Resources/app_icon.icns" 2>/dev/null
    rm -rf "$DESKTOP_PATH/Contents/Resources/app_icon.iconset"
fi

# 刷新桌面 (让Finder识别新app)
touch "$DESKTOP_PATH"

echo "✅ 番茄钟快捷方式已创建在桌面上！"
echo "   📍 $DESKTOP_PATH"
echo "   🍅 双击桌面上的「番茄钟」即可启动~"
