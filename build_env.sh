#!/bin/bash

# 顏色定義 | Color Definitions
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印帶顏色的消息 | Print colored messages
print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_info() {
    echo -e "${BLUE}[i]${NC} $1"
}

# 打印標題 | Print Title
echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║    Storyline 項目依賴安裝腳本 | Dependency Installation       ║"
echo "║    使用 conda activate storyline 激活環境後運行                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# ==========================================
# 步驟 0: 檢測操作系統
# Step 0: Detect OS
# ==========================================
print_info "檢測操作系統... | Detecting OS..."

if [[ "$OSTYPE" == "darwin"* ]]; then
    IS_MACOS=true
    IS_LINUX=false
    print_success "檢測到 MacOS 系統 | MacOS detected"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    IS_MACOS=false
    IS_LINUX=true
    print_success "檢測到 Linux 系統 | Linux detected"
else
    print_error "不支持的操作系統 | Unsupported operating system: $OSTYPE"
    exit 1
fi
echo ""

# ==========================================
# 步驟 1: 檢查 conda 環境
# Step 1: Check conda environment
# ==========================================
echo "[1/4] 檢查 conda 環境... | Checking conda environment..."

if [ -z "$CONDA_DEFAULT_ENV" ]; then
    print_error "未檢測到 conda 環境 | No conda environment detected"
    echo ""
    echo "請先運行: conda activate storyline"
    echo "Please run: conda activate storyline"
    exit 1
fi

if [ "$CONDA_DEFAULT_ENV" != "storyline" ]; then
    print_warning "當前環境: $CONDA_DEFAULT_ENV"
    echo ""
    read -p "建議使用 storyline 環境，是否繼續? | Continue anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "請運行: conda activate storyline"
        exit 1
    fi
else
    print_success "當前環境: storyline"
fi

# 顯示 Python 資訊
print_info "Python 資訊 | Python Info:"
echo "  版本 | Version: $(python --version 2>&1)"
echo "  路徑 | Path: $(which python)"
echo ""

# ==========================================
# 步驟 2: 檢查 FFmpeg
# Step 2: Check FFmpeg
# ==========================================
echo "[2/4] 檢查 FFmpeg... | Checking FFmpeg..."

if ! command -v ffmpeg &> /dev/null; then
    print_warning "未檢測到 FFmpeg | FFmpeg not detected"
    echo ""
    
    read -p "是否安裝 FFmpeg? | Install FFmpeg? (y/n) " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "正在安裝 FFmpeg... | Installing FFmpeg..."
        
        if [ "$IS_MACOS" = true ]; then
            if ! command -v brew &> /dev/null; then
                print_error "需要 Homebrew 來安裝 FFmpeg | Homebrew required to install FFmpeg"
                echo "請訪問: https://brew.sh"
                exit 1
            fi
            brew install ffmpeg
        elif [ "$IS_LINUX" = true ]; then
            if command -v apt-get &> /dev/null; then
                sudo apt-get update
                sudo apt-get install -y ffmpeg
            elif command -v yum &> /dev/null; then
                sudo yum install -y epel-release
                sudo yum install -y ffmpeg ffmpeg-devel
            else
                print_error "無法識別的包管理器 | Unrecognized package manager"
                exit 1
            fi
        fi
        
        if [ $? -eq 0 ]; then
            print_success "FFmpeg 安裝成功 | FFmpeg installed successfully"
        else
            print_error "FFmpeg 安裝失敗 | FFmpeg installation failed"
            exit 1
        fi
    else
        print_warning "跳過 FFmpeg 安裝（可能影響音影片處理功能）"
        print_warning "Skipping FFmpeg (may affect audio/video features)"
    fi
else
    print_success "FFmpeg 已安裝 | FFmpeg installed"
    echo "  版本 | Version: $(ffmpeg -version 2>&1 | head -n 1)"
fi
echo ""

# ==========================================
# 步驟 3: 下載項目資源
# Step 3: Download project resources
# ==========================================
echo "[3/4] 下載項目資源... | Downloading project resources..."

if [ -f "download.sh" ]; then
    print_info "執行資源下載腳本... | Running download script..."
    chmod +x download.sh
    ./download.sh
    
    if [ $? -eq 0 ]; then
        print_success "資源下載完成 | Resources downloaded successfully"
    else
        print_error "資源下載失敗 | Resource download failed"
        exit 1
    fi
else
    print_warning "未找到 download.sh | download.sh not found"
    echo "如需下載模型等資源，請手動執行 download.sh"
    echo "To download models, please run download.sh manually"
fi
echo ""

# ==========================================
# 步驟 4: 安裝 Python 依賴
# Step 4: Install Python dependencies
# ==========================================
echo "[4/4] 安裝 Python 依賴... | Installing Python dependencies..."

if [ ! -f "requirements.txt" ]; then
    print_error "未找到 requirements.txt | requirements.txt not found"
    exit 1
fi

print_info "正在安裝依賴包，請稍候... | Installing packages, please wait..."
echo ""

# 安裝依賴
print_info "安裝依賴包... | Installing dependencies..."

# 嘗試使用清華鏡像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

if [ $? -ne 0 ]; then
    print_warning "清華鏡像安裝失敗，嘗試使用默認源... | Tsinghua mirror failed, trying default..."
    pip install -r requirements.txt
    
    if [ $? -ne 0 ]; then
        print_error "依賴安裝失敗 | Dependency installation failed"
        echo ""
        echo "請嘗試手動安裝: pip install -r requirements.txt"
        exit 1
    fi
fi

print_success "依賴安裝完成 | Dependencies installed successfully"
echo ""

# ==========================================
# 安裝完成 | Installation Complete
# ==========================================
echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║          安裝成功！| Installation Successful!                 ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

print_info "環境資訊 | Environment Info:"
echo "  Conda 環境 | Conda Env: $CONDA_DEFAULT_ENV"
echo "  Python: $(python --version 2>&1)"
command -v ffmpeg &> /dev/null && echo "  FFmpeg: $(ffmpeg -version 2>&1 | head -n 1 | cut -d' ' -f3)"
echo ""

print_success "現在可以運行項目了！| You can now run the project!"
