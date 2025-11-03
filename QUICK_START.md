# Quick Start Guide

## For New Developers - Get Running in 3 Minutes

### Step 1: Setup (1 minute)

```bash
# Navigate to project
cd RedLog

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install the package
pip install -e .
```

You should see:
```
Successfully installed redlog-0.1.0
```

### Step 2: Configure (30 seconds)

Edit `examples/world-path.txt`:

```
C:\Users\YourName\AppData\Roaming\.minecraft\saves\YourWorld

0,-60,0
```

Replace:
- First line: Your actual Minecraft world path
- Second line: Coordinates where gates will be built

### Step 3: Run (30 seconds)

```bash
cd examples
python basic_usage.py
```

You should see:
```
Successfully built 1 circuit(s) with 7 blocks!
NOT gate built at (0, -60, 0)
```

### Step 4: Check In-Game

1. Open Minecraft
2. Load your world
3. Navigate to the coordinates you specified
4. You should see logic gates built!

## Common Issues

**"ModuleNotFoundError: No module named 'redlog'"**
→ Did you run `pip install -e .` from the RedLog root directory?

**"FileNotFoundError: world-path.txt"**
→ Make sure you're in the `examples/` directory when running

**Gates don't appear in game**
→ Make sure Minecraft was closed when you ran the script

## What Next?

Check out `examples/basic_usage.py` - it has 7 different examples you can uncomment and try:

1. Single NOT gate
2. Single NOR gate
3. Multiple gates in a row
4. Loop creation
5. Method chaining
6. Truth table testing
7. **Rotation demo** (gates facing different directions!)

## Code Examples

### Simplest Example

```python
from redlog.core import RedstoneFactory
from redlog.gates import NOTGate

# Build one gate
factory = RedstoneFactory("path/to/world")
factory.add_circuit(NOTGate(100, 64, 200)).build()
```

### With Rotation

```python
# Build 4 gates facing different directions
for i, rot in enumerate([0, 90, 180, 270]):
    factory.add_circuit(NOTGate(100 + i*10, 64, 200, rotation=rot))
factory.build()
```

---

**That's it! You're ready to build redstone circuits with Python!** 🎮⚡
