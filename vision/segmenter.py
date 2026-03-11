import cv2
import numpy as np
import os

class RegionSegmenter:
    def __init__(self, classifier):
        print("[INFO] Initializing Region Segmenter...")
        self.classifier = classifier

    def segment_and_build_graph(self, image_path):
        if not os.path.exists(image_path):
            print("[ERROR] Image not found for segmentation.")
            return {}

        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Detect broad edges
        edges = cv2.Canny(gray, 50, 150)

        # Dilate heavily to merge text and nearby elements into unified "blocks"
        kernel = np.ones((15, 15), np.uint8) 
        dilated = cv2.dilate(edges, kernel, iterations=2)

        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        scene_graph = {"regions": []}
        h_img, w_img = img.shape[:2]

        print(f"[INFO] Found {len(contours)} raw contours. Filtering...")

        for i, c in enumerate(contours):
            x, y, w, h = cv2.boundingRect(c)
            area = w * h

            # Ignore tiny noise regions (less than 2% of image)
            if area < (h_img * w_img * 0.02):
                continue

            # Determine relative position for the LLM context
            pos_y = "top" if y < h_img/3 else "bottom" if y > (2*h_img)/3 else "middle"
            pos_x = "left" if x < w_img/3 else "right" if x > (2*w_img)/3 else "center"
            position = f"{pos_y}-{pos_x}"

            # Crop the region
            crop_img = img[y:y+h, x:x+w]

            # Pass the cropped image directly to our updated classifier!
            analysis = self.classifier.analyze_region(crop_img)

            region_data = {
                "id": i,
                "position": position,
                "type": analysis["type"],
                "content": analysis["text"],
            }
            scene_graph["regions"].append(region_data)

        print("\n[SUCCESS] SCENE GRAPH GENERATED:")
        for r in scene_graph["regions"]:
            print(f"  ├ Region {r['id']} ({r['position']}): {r['type'].upper()} | Text: {r['content'][:30]}...")

        return scene_graph