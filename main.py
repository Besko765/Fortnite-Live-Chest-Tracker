from difflib import SequenceMatcher
import time
import warnings
import cv2
import easyocr
import mss
import numpy as np

warnings.filterwarnings("ignore", category=UserWarning)


def preprocess_for_ocr(frame):
    """
    Izoluje białe litery powiadomienia XP z tła gry.
    Zwraca: (obraz_dla_ocr, liczba_bialych_pikseli)
    """
    lower_white = np.array([225, 225, 225])
    upper_white = np.array([255, 255, 255])
    mask = cv2.inRange(frame, lower_white, upper_white)

    white_pixel_count = cv2.countNonZero(mask)
    inverted = cv2.bitwise_not(mask)
    return inverted, white_pixel_count


def is_valid_chest(detected_texts: list[str]) -> bool:
    """Sprawdza podobieństwo do 'SKRZYNIA' (tolerancja na błędy OCR) z wykluczeniem amunicji."""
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

    print("Ładowanie modelu OCR (jednorazowo ~4s)...")
    reader = easyocr.Reader(["pl"], gpu=False, verbose=False)

    chest_count = 0
    last_detection_time = 0
    cooldown_seconds = 3.0

    last_ocr_time = 0
    ocr_interval = 0.25  # Możemy sprawdzać częściej, bo OCR odpala się tylko przy białych pikselach!
    min_white_pixels = 80  # Próg "Strażnika pikseli"

    with mss.MSS() as sct:
        print("Skaner gotowy! Naciśnij 'q' w oknie podglądu, aby zakończyć.")

        while True:
            current_time = time.time()

            screenshot = sct.grab(monitor)
            frame = np.array(screenshot)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

            processed, white_pixels = preprocess_for_ocr(frame)

            # STRAŻNIK PIKSELI: Odpalamy ciężki OCR tylko wtedy, gdy na ekranie faktycznie pojawił się biały tekst!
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
                    print(f"[DEBUG OCR]: {detected_texts} (białe px: {white_pixels})")

                    if is_valid_chest(detected_texts) and (
                        current_time - last_detection_time >= cooldown_seconds
                    ):
                        chest_count += 1
                        last_detection_time = current_time
                        print(f"\n>>> WYKRYTO SKRZYNIĘ! Łącznie: {chest_count} <<<\n")

            processed_bgr = cv2.cvtColor(processed, cv2.COLOR_GRAY2BGR)
            combined_view = np.hstack((frame, processed_bgr))

            cv2.putText(
                combined_view,
                f"Skrzynie: {chest_count}",
                (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 255, 0),
                2,
            )

            cv2.imshow("Chester - Original vs OCR Filter", combined_view)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cv2.destroyAllWindows()
    print(f"Koniec sesji. Otwarte skrzynie: {chest_count}")


if __name__ == "__main__":
    main()