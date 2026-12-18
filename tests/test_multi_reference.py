import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("seedance_nodes", Path(__file__).parents[1] / "nodes.py")
nodes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nodes)


class MultiReferenceTests(unittest.TestCase):
    def content(self, **kwargs):
        defaults = dict(prompt="test", image_role="reference_image", first_frame_url="",
                        last_frame_url="", reference_image_urls="", reference_video_urls="",
                        reference_audio_urls="")
        defaults.update(kwargs)
        return nodes._build_content(**defaults)

    @patch.object(nodes, "_image_to_data_uri", side_effect=lambda image: "data:" + str(image))
    def test_local_and_remote_reference_order(self, encode):
        content = self.content(image="cat", reference_images=("office", "desk"),
                               reference_image_urls="https://example.com/extra.png")
        refs = content[1:]
        self.assertEqual([r["role"] for r in refs], ["reference_image"] * 4)
        self.assertEqual([r["image_url"]["url"] for r in refs],
                         ["data:cat", "data:office", "data:desk", "https://example.com/extra.png"])

    @patch.object(nodes, "_image_to_data_uri", return_value="data:image/png;base64,AA")
    def test_first_frame_conflict(self, encode):
        with self.assertRaisesRegex(RuntimeError, "First/last frame mode"):
            self.content(image_role="first_frame", image="cat", reference_images=("office",))

    @patch.object(nodes, "_image_to_data_uri", return_value="data:image/png;base64,AA")
    def test_original_first_and_last_frame(self, encode):
        content = self.content(image_role="first_frame", image="cat", last_frame_image="end")
        self.assertEqual([x["role"] for x in content[1:]], ["first_frame", "last_frame"])

    def test_optional_ports(self):
        ports = nodes.SeedanceGenerateNode.INPUT_TYPES()["optional"]
        self.assertEqual(ports["reference_image_2"], ("IMAGE",))
        self.assertEqual(ports["reference_image_3"], ("IMAGE",))


if __name__ == "__main__":
    unittest.main()
