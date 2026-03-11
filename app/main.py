import sys
import os

# Add the parent directory to sys.path so we can import 'vision' from inside 'app'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtWidgets import QApplication
from app.selector import RegionSelector
from app.capture import capture_region
from vision.classifier import LayoutClassifier
from vision.segmenter import RegionSegmenter

# 1. Initialize the models BEFORE the UI loads (Crucial for the <5s speed constraint)
print("[INFO] Starting application. Loading Layout Classifier & Segmenter...")
classifier = LayoutClassifier()
segmenter = RegionSegmenter(classifier)
print("[INFO] Models loaded. Ready for screen capture.")

def handle_capture(x, y, w, h):
    print(f"\n[INFO] Captured Region -> X:{x} Y:{y} W:{w} H:{h}")

    try:
        # Capture the image
        image_path = capture_region(x, y, w, h)
        
        # Fallback just in case your capture_region doesn't return the path string
        if not image_path:
            image_path = "region.png"
            
        print(f"[INFO] Screenshot saved at: {image_path}")

        # Step 2 & 3: Segment the image and build the Scene Graph
        print("[INFO] Running Semantic Segmentation...")
        scene_graph = segmenter.segment_and_build_graph(image_path)
        
        print(f"\n[SUCCESS] Pipeline Complete! Scene Graph contains {len(scene_graph.get('regions', []))} logical blocks.")
        print("[INFO] Ready to hand off to Narration Engine (Step 4)...")

    except Exception as e:
        print("[ERROR] Failed to process region:", repr(e))

    # Close the UI loop once processing is handed off
    QApplication.quit()

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Launch overlay selector
    print("[INFO] Press and drag to select a screen region...")
    selector = RegionSelector(on_capture_callback=handle_capture)

    sys.exit(app.exec())