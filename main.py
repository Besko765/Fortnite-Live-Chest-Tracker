from difflib import SequenceMatcher
import time
import warnings
import cv2
import easyocr
import mss
import numpy as np

from storage import load_stats, save_session

warnings.filterwarnings("ignore", category=UserWarning)


def preprocess_for_ocr(frame):
    lower_white = np.array([225, 225, 225])
    upper_white = np.array([255, 255, 255])
    mask = cv2.inRange(frame, lower_white, upper_white)

    white_pixel_count = cv2.countNonZero(mask)
    inverted = cv2.bitwise_not(mask)
    return inverted, white_pixel_count


def is_valid_chest(detected_texts: list[str]) -> bool:
    full_text = " ".join(detected_texts).upper()
    if "AMUNIC" in full_text:
        return False

    for word in full_text.split():
        if SequenceMatcher(None, word, "SKRZYNIA").ratio() >= 0.75:
            return True
    return False


def main():
    monitor = {
        "top": 250,
        "left": 1180,
        "width": 300,
        "height": 150,
    }

    # Wczytujemy dotychczasowy rekord z pliku JSON
    history = load_stats()
    previous_total = history["total_chests"]

    print(f"Dotychczas otwarte skrzynki: {previous_total}")
    print("Ładowanie modelu OCR (jednorazowo ~4s)...")
    reader = easyocr.Reader(["pl"], gpu=False, verbose=False)

    session_chests = 0
    session_start_time = time.time()
    last_detection_time = 0
    cooldown_seconds = 3.0

    last_ocr_time = 0
    ocr_interval = 0.25
    min_white_pixels = 80

    with mss.MSS() as sct:
        print("Skaner gotowy! Naciśnij 'q' w oknie podglądu, aby zapisać i zakończyć.")

        while True:
            current_time = time.time()

            screenshot = sct.grab(monitor)
            frame = np.array(screenshot)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

            processed, white_pixels = preprocess_for_ocr(frame)

            if white_pixels >= min_white_pixels and (
                current_time - last_ocr_time >= ocr_interval
            ):
                last_ocr_time = current_time

                detected_texts = reader.readtext(
                    processed,
                    detail=0,
                    allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+ ",
                )

                if detected_texts:
                    if is_valid_chest(detected_texts) and (
                        current_time - last_detection_time >= cooldown_seconds
                    ):
                        session_chests += 1
                        last_detection_time = current_time
                        print(
                            f">>> WYKRYTO SKRZYNIĘ! Sesja: {session_chests} | Łącznie: {previous_total + session_chests} <<<"
                        )

            processed_bgr = cv2.cvtColor(processed, cv2.COLOR_GRAY2BGR)
            combined_view = np.hstack((frame, processed_bgr))

            # Wyświetlamy wynik sesji oraz wynik całkowity
            cv2.putText(
                combined_view,
                f"Sesja: {session_chests} (Total: {previous_total + session_chests})",
                (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (0, 255, 0),
                2,
            )

            cv2.imshow("Chester - Original vs OCR Filter", combined_view)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cv2.destroyAllWindows()

    session_duration = time.time() - session_start_time
    updated_stats = save_session(session_chests, session_duration)

    print("\n--- PODSUMOWANIE SESJI ---")
    print(f"Otwarte w tej sesji: {session_chests}")
    print(f"Łącznie wszystkich skrzynek: {updated_stats['total_chests']}")
    print("Dane zapisane w stats.json!")


if __name__ == "__main__":
    main()