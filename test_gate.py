import json, struct, subprocess, sys, tempfile, unittest
from pathlib import Path

class MeshGate(unittest.TestCase):
    def test_depth(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bounds.glb'
            for z, expected in [(0.00022, False), (0.884, True)]:
                # Minimal header fixture: this gate only inspects accessor bounds.
                data = {'meshes':[{'primitives':[{'attributes':{'POSITION':0}}]}],
                        'accessors':[{'min':[0,0,0], 'max':[1,0.744,z]}]}
                chunk = json.dumps(data).encode()
                chunk += b' ' * (-len(chunk) % 4)
                path.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 20+len(chunk), len(chunk), 0x4E4F534A) + chunk)
                result = subprocess.run([sys.executable, Path(__file__).with_name('mesh_gate.py'), path], capture_output=True)
                self.assertEqual(result.returncode == 0, expected)
                if not expected:
                    self.assertIn(b'HOLD', result.stderr)

if __name__ == '__main__':
    unittest.main()
