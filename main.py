import time
import cv2
import mss
import numpy as np


def main():
    # Definiujemy wycinek ekranu (Region of Interest) w pikselach.
    # Dla ekranu Full HD (1920x1080) środek/okolice paska XP to mniej więcej te okolice:
    monitor = {
        "top": 250,  # odległość od górnej krawędzi ekranu
        "left": 1180,  # odległość od lewej krawędzi ekranu
        "width": 300,  # szerokość wycinka
        "height": 150,  # wysokość wycinka
    }

    with mss.MSS() as sct:
        print("Uruchamiam podgląd... Naciśnij 'q' w oknie podglądu, aby wyjść.")

        while True:
            start_time = time.time()

            # 1. Przechwycenie wycinka ekranu bezpośrednio do RAM-u
            screenshot = sct.grab(monitor)

            # 2. Konwersja na tablicę NumPy (format zrozumiały dla OpenCV)
            frame = np.array(screenshot)

            # 3. Usunięcie kanału przezroczystości (BGRA -> BGR)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

            # Obliczamy FPS naszego "skanera", żeby sprawdzić wydajność
            fps = 1 / (time.time() - start_time)
            cv2.putText(
                frame,
                f"FPS: {int(fps)}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2,
            )

            # Wyświetlamy podgląd tego, co "widzi" nasz skrypt
            cv2.imshow("Fortnite ROI Preview", frame)

            # Warunek wyjścia: kliknij okno podglądu i wciśnij 'q'
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()