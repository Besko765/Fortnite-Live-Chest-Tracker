from difflib import SequenceMatcher
import warnings
import cv2
import easyocr
import numpy as np

warnings.filterwarnings("ignore", category=UserWarning)


def preprocess_for_ocr(frame):
    lower_white = np.array([225, 225, 225])
    upper_white = np.array([255, 255, 255])
    mask = cv2.inRange(frame, lower_white, upper_white)
    return cv2.bitwise_not(mask)


def is_valid_chest(detected_texts: list[str]) -> bool:
    full_text = " ".join(detected_texts).upper()
    if "AMUNIC" in full_text:
        return False
    for word in full_text.split():
        if SequenceMatcher(None, word, "SKRZYNIA").ratio() >= 0.75:
            return True
    return False


img = cv2.imread("test_chest.png")
processed = preprocess_for_ocr(img)

reader = easyocr.Reader(["pl"], gpu=False, verbose=False)
texts = reader.readtext(processed, detail=0, allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+ ")

print("Wykryty tekst:", texts)
print("Czy to skrzynia?:", is_valid_chest(texts))

cv2.imshow("Wynik filtra", processed)
cv2.waitKey(0)
cv2.destroyAllWindows()