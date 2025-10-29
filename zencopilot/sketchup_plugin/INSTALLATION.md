# Zoning Copilot SketchUp Plugin - Installation Guide

## Prerequisites

1. **SketchUp 2017 or later** (Free, Make, or Pro)
2. **Zoning Copilot API running** on `http://localhost:8000`

---

## Installation Steps

### Option 1: Install via Extension Manager (Recommended)

1. **Create a ZIP file** containing:
   - `zoning_copilot.rb`
   - `zoning_copilot/` folder (with `main.rb` inside)

2. **Open SketchUp**

3. Go to **Window** > **Extension Manager**

4. Click **Install Extension** button

5. Select the ZIP file you created

6. Click **Yes** to install

7. Restart SketchUp

### Option 2: Manual Installation

1. **Locate your SketchUp Plugins folder:**

   **Mac:**
   ```
   ~/Library/Application Support/SketchUp [VERSION]/SketchUp/Plugins/
   ```
   
   **Windows:**
   ```
   C:\Users\[USERNAME]\AppData\Roaming\SketchUp\SketchUp [VERSION]\SketchUp\Plugins\
   ```

2. **Copy files** to the Plugins folder:
   - Copy `zoning_copilot.rb` directly into `Plugins/`
   - Copy the entire `zoning_copilot/` folder into `Plugins/`

3. **Restart SketchUp**

---

## Verify Installation

After restarting SketchUp, you should see:

- **Plugins** menu → **Zoning Copilot** submenu

The submenu should contain:
- Import Zoning Envelope...
- Settings...
- About

---

## First Use

### 1. Start the Zoning Copilot API

```bash
cd /path/to/zoning_project
source venv/bin/activate
cd zencopilot
uvicorn api.main:app --reload --port 8000
```

Verify the API is running by visiting: http://localhost:8000/health

### 2. Open SketchUp

Create a new model or open an existing one.

### 3. Import an Envelope

1. Go to **Plugins** > **Zoning Copilot** > **Import Zoning Envelope...**

2. Enter a parcel ID:
   - Example: `02000184.` (712 Cass Ave, Detroit)
   - Example: `18007150.` (1573 Livernois, Detroit)

3. Click **OK**

4. The 3D envelope will be imported!

---

## Sample Parcel IDs to Try

| Parcel ID | Address | Zone | Type |
|-----------|---------|------|------|
| `02000184.` | 712 Cass Ave | 420 | Downtown High-Rise |
| `18007150.` | 1573 Livernois | 120 | Low-Density Residential |
| `18007098.` | 3495 Livernois | 220 | Townhome/Rowhouse |
| `16017035.` | 2128 Livernois | 240 | Multi-Family |
| `16000253-7` | 5803 W Fort | 340 | Commercial |

---

## Troubleshooting

### "Failed to fetch envelope data"

**Cause:** API is not running or not accessible

**Solution:**
1. Check if API is running: `curl http://localhost:8000/health`
2. Start the API if needed (see "First Use" above)
3. Check Settings: **Plugins** > **Zoning Copilot** > **Settings**
4. Verify API URL is `http://localhost:8000`

### "No buildable area for this parcel"

**Cause:** Setbacks consume the entire lot (common for small residential lots)

**Solution:**
- Try a larger parcel or commercial property
- Commercial zones (340, 420) have minimal/no setbacks

### Plugin doesn't appear in menu

**Cause:** Installation incomplete or SketchUp not restarted

**Solution:**
1. Verify files are in correct location
2. Check Ruby Console: **Window** > **Ruby Console**
3. Look for any error messages
4. Restart SketchUp completely

---

## Uninstallation

1. Close SketchUp

2. Delete these files from the Plugins folder:
   - `zoning_copilot.rb`
   - `zoning_copilot/` (entire folder)

3. Restart SketchUp

---

## Support

For issues or questions:
- Check API logs for errors
- Verify parcel ID exists in database
- Try with a known working parcel ID first

---

## What Gets Imported

When you import a zoning envelope, SketchUp creates:

- **3D Geometry:** Buildable envelope as a solid group
- **Color Coding:** 
  - Residential (100-200): Light blue
  - Commercial (300): Orange
  - High-Rise (400): Purple
- **Metadata:** Parcel ID, address, zoning, metrics
- **Group Name:** "Envelope - [Address]"

You can:
- Move, rotate, scale the envelope
- Use as a massing guide
- Export to other formats
- Analyze shadow studies
- Create architectural designs within the envelope

