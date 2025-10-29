#!/bin/bash
# Package the SketchUp plugin for distribution

echo "📦 Packaging Zoning Copilot SketchUp Plugin..."

# Create dist directory
mkdir -p dist

# Remove old package if exists
rm -f dist/zoning_copilot.rbz

# Create ZIP (RBZ is just a renamed ZIP)
cd ..
zip -r sketchup_plugin/dist/zoning_copilot.rbz \
  sketchup_plugin/zoning_copilot.rb \
  sketchup_plugin/zoning_copilot/main.rb \
  -x "*.DS_Store" "*.git*" "*__pycache__*"

cd sketchup_plugin

echo ""
echo "✅ Plugin packaged successfully!"
echo ""
echo "📦 Package location:"
echo "   $(pwd)/dist/zoning_copilot.rbz"
echo ""
echo "📖 Installation instructions:"
echo "   1. Open SketchUp"
echo "   2. Window → Extension Manager"
echo "   3. Install Extension → Select zoning_copilot.rbz"
echo "   4. Restart SketchUp"
echo ""
echo "   Or see INSTALLATION.md for manual installation"
echo ""

