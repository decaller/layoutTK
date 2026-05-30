# Incident Report: Blank CadQuery 3D View Resolution

## Symptom
When opening the CadQuery 3D viewer in the IDE (using `Alt+V`), the viewer loads its control panel but displays a blank canvas without rendering the 3D model (e.g. returning an empty `[{}, {}]` JSON array).

---

## Root Causes

1. **Stale/Missing package wrapper (`cq_server`):**
   Standard CadQuery scripts import model registration via:
   ```python
   from cq_server.ui import show_object
   show_object(final_model)
   ```
   Because the installed wrapper version `0.1.5` only packages a custom `src` module and lacks the standard `cq_server` module namespace, this import fails silently inside `sample.py`'s `try...except ImportError` block. The model is never registered, resulting in a blank response.

2. **OpenCascade (OCP) Version Incompatibility:**
   Newer versions of OpenCascade (OCP 7.8+) deprecated and removed the `.HashCode()` method from topological shapes (`TopoDS_Shape`). The installed version of `jupyter-cadquery` still invokes `s.HashCode(MAX_HASH_KEY)` during rendering, throwing a silent `AttributeError` inside the server:
   ```
   AttributeError: 'OCP.OCP.TopoDS.TopoDS_Solid' object has no attribute 'HashCode'
   ```

---

## Resolution Steps

Follow these three simple steps to recreate the fix on any clean environment:

### Step 1: Monkey-Patch OpenCascade HashCode in the Server
Open the server entrypoint file in your virtual environment:
📄 `venv/lib/python3.14/site-packages/src/server.py`

Immediately below the imports, append the following compatibility monkey-patch:
```python
try:
    import OCP.TopoDS
    if not hasattr(OCP.TopoDS.TopoDS_Shape, "HashCode"):
        OCP.TopoDS.TopoDS_Shape.HashCode = lambda self, max_val: hash(self)
except ImportError:
    pass
```

### Step 2: Create the Mock `cq_server` Namespace
Create a new package directory under `site-packages`:
```bash
mkdir -p venv/lib/python3.14/site-packages/cq_server
```

Create the two package files:

1. **`__init__.py`**
   📄 `venv/lib/python3.14/site-packages/cq_server/__init__.py`
   ```python
   # Mock cq_server package to allow standard cadquery imports
   ```

2. **`ui.py`**
   📄 `venv/lib/python3.14/site-packages/cq_server/ui.py`
   ```python
   # Mock cq_server.ui module for rendering in custom cadquery-server

   def show_object(model, **kwargs):
       """
       Renders the model on the CadQuery server view.
       """
       import src.server
       src.server.show(model)
   ```

### Step 3: Restart the Server
Restart the `cq-server` process to apply all changes:
```bash
# Stop the old running instance
pkill -f cq-server

# Run the server again
./venv/bin/cq-server
```

Open the viewer panel again using `Alt+V` (or via `Ctrl+Shift+P` -> `Open CadQuery viewer`). Your 3D shapes will now render and auto-update dynamically upon saving!
