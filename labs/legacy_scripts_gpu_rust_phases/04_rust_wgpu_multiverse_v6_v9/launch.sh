#!/bin/bash
# Beale V6 - Quick Launch Script

set -e

echo "🚀 Beale Cipher Cracker V8.2.1 - Launcher"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Check Rust installation
if ! command -v cargo &> /dev/null; then
    echo "❌ Rust not found. Installing..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source "$HOME/.cargo/env"
fi

# Check Vulkan
if ! command -v vulkaninfo &> /dev/null; then
    echo "⚠️  Vulkan tools not found. Install with:"
    echo "   sudo apt install mesa-vulkan-drivers vulkan-tools"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Check core data files
if [ ! -f "data/beale_cipher1.txt" ]; then
    echo "❌ Cipher 1 file not found: data/beale_cipher1.txt"
    exit 1
fi

if [ ! -f "data/declaration.txt" ]; then
    echo "⚠️  Declaration file not found (data/declaration.txt). Using fallback text."
fi

# Optional: Check for V8.0 Multiverse files
if [ ! -f "data/beale_cipher2.txt" ]; then
    echo "ℹ️  Cipher 2 not found. Pass 2, 3 will be empty."
fi

if [ ! -f "data/beale_cipher2_deciphered.txt" ]; then
    echo "ℹ️  C2 Deciphered text not found. Pass 4 will use fallback."
fi

echo "✅ Prerequisites OK"
echo ""
echo "Building in RELEASE mode (optimized)..."
cargo build --release

echo ""
echo "🎮 Launching GPU engine..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
RUST_LOG=info cargo run --release
