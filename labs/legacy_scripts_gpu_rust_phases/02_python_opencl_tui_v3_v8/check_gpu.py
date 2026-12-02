import pyopencl as cl
platforms = cl.get_platforms()
for p in platforms:
    print(f"Platform: {p.name}")
    devices = p.get_devices()
    for d in devices:
        print(f"  - Device: {d.name} ({d.type})")
