# Zoning Copilot - Quick Start Guide

Get up and running in **5 minutes**! ⚡

---

## Step 1: Start the API (2 min)

Open Terminal and run:

```bash
cd /Users/mohameddarwiche/zoning_project
source venv/bin/activate
cd zencopilot
uvicorn api.main:app --reload --port 8000
```

✅ **Verify it's running:** Open http://localhost:8000/health in browser

You should see:
```json
{
  "status": "healthy",
  "database": "connected",
  "parcels": 400,
  "zones": 8
}
```

**Keep this terminal open!** The plugin needs the API running.

---

## Step 2: Install Plugin (1 min)

### Option A: Extension Manager (Easiest)

1. Open **SketchUp**
2. Go to **Window** → **Extension Manager**
3. Click **Install Extension**
4. Navigate to: `/Users/mohameddarwiche/zoning_project/zencopilot/sketchup_plugin/dist/zoning_copilot.rbz`
5. Click **OK** to install
6. **Restart SketchUp**

### Option B: Manual Install

1. Copy files to Plugins folder:
   ```bash
   # Mac
   cp zoning_copilot.rb ~/Library/Application\ Support/SketchUp\ */SketchUp/Plugins/
   cp -r zoning_copilot ~/Library/Application\ Support/SketchUp\ */SketchUp/Plugins/
   ```

2. Restart SketchUp

---

## Step 3: Import Your First Envelope (2 min)

1. **Open SketchUp** (new file or existing model)

2. Go to **Plugins** → **Zoning Copilot** → **Import Zoning Envelope...**

3. **Enter a Parcel ID:**
   
   Try this downtown high-rise:
   ```
   02000184.
   ```

4. **Click OK**

5. **Watch the magic!** 🎉

---

## 🎯 What You'll See

The plugin will:

1. **Fetch data** from the API (1-2 seconds)
2. **Create 3D geometry** showing the buildable envelope
3. **Apply color** based on zoning type
4. **Add metadata** (address, zoning, metrics)
5. **Zoom to fit** the imported envelope

### The Result:

- **Purple 3D shape** = Buildable volume
- **Group name**: "Envelope - 712 CASS, Detroit, MI 48226"
- **Height**: 300 feet (25 stories allowed)
- **Rich metadata**: Right-click → Entity Info → Attributes

---

## 🎨 Try Different Zoning Types

Import these to see variety:

### 🏢 Downtown High-Rise
```
Parcel ID: 02000184.
Result: 300ft tall, purple, no setbacks
```

### 🏘️ Residential
```
Parcel ID: 18007150.
Result: 35ft tall, blue, with setbacks
```

### 🏪 Commercial
```
Parcel ID: 16000253-7
Result: 60ft tall, orange, no setbacks
```

---

## 💡 Pro Tips

### View Metadata
1. Select the envelope (click it)
2. **Window** → **Entity Info**
3. Click **Attributes** button
4. See: address, zoning, lot size, buildable area, height limits, etc.

### Use as Design Guide
- The envelope shows the **maximum buildable volume**
- Design your building **inside** this envelope
- Anything outside violates zoning

### Shadow Studies
1. Import envelope
2. **Window** → **Shadows**
3. Check "Display Shadows"
4. Move time slider to see sun impact

### Export
The envelope is standard SketchUp geometry:
- Export to DWG, DXF, OBJ, etc.
- Use in other software (Revit, Rhino, etc.)
- Generate renderings

---

## 🐛 Troubleshooting

### "Failed to fetch envelope data"

**Problem:** API not running or wrong URL

**Fix:**
```bash
# Check if API is running
curl http://localhost:8000/health

# If not, start it (see Step 1)
```

### "No buildable area for this parcel"

**Problem:** Setbacks consume entire lot (common for small residential)

**Fix:** Try a larger or commercial parcel:
- Commercial zones (340, 420) have no/minimal setbacks
- Use the examples above

### Plugin menu doesn't appear

**Problem:** Installation incomplete or SketchUp not restarted

**Fix:**
1. Check Ruby Console: **Window** → **Ruby Console**
2. Look for error messages
3. Verify files in Plugins folder
4. **Completely quit and restart SketchUp**

---

## 🎓 Next Steps

### Learn More
- Read full [README.md](README.md)
- See [INSTALLATION.md](INSTALLATION.md) for details
- Try all sample parcels

### Build Your Workflow
1. Get parcel ID from Detroit Open Data Portal
2. Import envelope in SketchUp
3. Design building within envelope
4. Export to your preferred CAD/BIM software

### Generate Reports
Use the API to generate PDF reports:
```bash
curl -X POST http://localhost:8000/reports/envelope-pdf \
  -H "Content-Type: application/json" \
  -d '{"parcel_id": "02000184."}' \
  -o report.pdf
```

---

## 📊 Sample Parcels Cheat Sheet

Keep this handy for quick tests:

| What to Test | Parcel ID | Address |
|--------------|-----------|---------|
| **High-rise downtown** | `02000184.` | 712 Cass Ave |
| **Residential house** | `18007150.` | 1573 Livernois |
| **Townhome** | `18007098.` | 3495 Livernois |
| **Multi-family** | `16017035.` | 2128 Livernois |
| **Commercial** | `16000253-7` | 5803 W Fort |

---

## ✅ Success Checklist

You're ready when you can:

- [ ] Start the API and see health check
- [ ] See "Zoning Copilot" in Plugins menu
- [ ] Import envelope for `02000184.`
- [ ] See purple 3D geometry in model
- [ ] View metadata in Entity Info

---

## 🆘 Need Help?

1. **Check API logs** in the terminal where you started it
2. **Check Ruby Console** in SketchUp (Window → Ruby Console)
3. **Verify parcel exists** by checking API: http://localhost:8000/health
4. **Start with known working parcels** (use the ones above)

---

**You're all set! Start designing within real zoning constraints! 🏗️✨**

---

© 2025 Zoning Copilot

