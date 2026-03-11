import cv2
import pytesseract
import numpy as np
import os

class LayoutClassifier:
    def __init__(self):
        print("[INFO] Initializing Spatial Layout Classifier & OCR")
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    def preprocess(self, img):
        h, w = img.shape[:2]
        if max(h, w) > 1200:
            scale = 900 / max(h, w)
            img = cv2.resize(img, None, fx=scale, fy=scale)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        return img, gray

    def extract_text_features(self, gray, img_area):
        data = pytesseract.image_to_data(gray, output_type=pytesseract.Output.DICT)
        text_area = 0
        word_boxes = []
        extracted_words = [] # Keep track of actual text for later!

        for i, word in enumerate(data["text"]):
            clean_word = word.strip()
            if clean_word:
                w, h = data["width"][i], data["height"][i]
                text_area += w * h
                word_boxes.append((data["left"][i], data["top"][i], w, h))
                extracted_words.append(clean_word)

        word_count = len(word_boxes)
        text_ratio = text_area / img_area if img_area > 0 else 0
        full_text = " ".join(extracted_words)

        return word_count, text_ratio, full_text

    def detect_axes(self, gray):
        edges = cv2.Canny(gray, 50, 150)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, minLineLength=120, maxLineGap=15)
        horizontal, vertical = 0, 0
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                if abs(y1 - y2) < 10: horizontal += 1
                if abs(x1 - x2) < 10: vertical += 1
        return horizontal, vertical

    def detect_boxes(self, gray):
        thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 11, 2)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        box_count, bar_like = 0, 0
        for c in contours:
            x, y, w, h = cv2.boundingRect(c)
            if w * h < 200: continue
            aspect = w / float(h)
            if 0.5 < aspect < 3: box_count += 1
            if aspect > 3 or aspect < 0.3: bar_like += 1
        return box_count, bar_like

    def analyze_region(self, img_array):
        """
        Takes an OpenCV image array (a cropped region), 
        determines its layout, and extracts its text.
        """
        img, gray = self.preprocess(img_array)
        h, w = gray.shape[:2]
        area = h * w

        # Extract features
        word_count, text_ratio, extracted_text = self.extract_text_features(gray, area)
        horizontal_axes, vertical_axes = self.detect_axes(gray)
        box_count, bar_like = self.detect_boxes(gray)

        # Scoring System
        scores = {"chart": 0, "ui": 0, "document": 0, "image": 0}

        if text_ratio > 0.08: scores["document"] += 3
        if word_count > 30: scores["document"] += 2
        
        if horizontal_axes >= 1 and vertical_axes >= 1: scores["chart"] += 4
        if bar_like > 5: scores["chart"] += 2
        
        if box_count > 15: scores["ui"] += 3
        if 5 < box_count <= 15: scores["ui"] += 1
        
        if text_ratio < 0.02 and word_count < 3: scores["image"] += 3

        layout = max(scores, key=scores.get)

        # Return both the layout type AND the text we found
        return {
            "type": layout,
            "text": extracted_text[:200], # Keep it brief for the AI prompt later
            "word_count": word_count
        }