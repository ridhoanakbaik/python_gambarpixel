import cv2, sys, os
from datetime import datetime

def load_cascade():
    candidates = [
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml",
        cv2.data.haarcascades + "haarcascade_frontalface_alt2.xml",
        cv2.data.haarcascades + "haarcascade_frontalface_alt.xml",
    ]
    for p in candidates:
        if os.path.exists(p):
            c = cv2.CascadeClassifier(p)
            if not c.empty():
                return c, p
    return None, None

def enhance_gray(gray):
    gray = cv2.equalizeHist(gray)
    gray = cv2.bilateralFilter(gray, 5, 50, 50)
    return gray

def main():
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # ganti 0 -> 1/2 jika pakai kamera lain
    if not cap.isOpened():
        print("Gagal membuka kamera. Pastikan tidak dipakai app lain / coba ganti indeks kamera.")
        sys.exit(1)

    # resolusi moderat biar lancar
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    face_cascade, cascade_path = load_cascade()
    if face_cascade is None:
        print("Gagal memuat Haar Cascade.")
        sys.exit(1)

    print(f"Menggunakan cascade: {cascade_path}")
    print("Tombol: 'd' debug on/off, 'q'/ESC keluar.")

    debug = False
    debug_window_open = False  # kita kelola sendiri status window debug

    while True:
        ok, frame = cap.read()
        if not ok:
            print("Gagal membaca frame.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        proc = enhance_gray(gray)

        faces = face_cascade.detectMultiScale(
            proc,
            scaleFactor=1.1,
            minNeighbors=4,
            minSize=(50, 50)
        )

        for i, (x, y, w, h) in enumerate(faces, 1):
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(frame, f"Face {i}", (x, y-8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

        status = f"Faces: {len(faces)} | {datetime.now().strftime('%H:%M:%S')}"
        cv2.putText(frame, status, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (20,180,255), 2)

        # window utama
        cv2.imshow("Multi Face Detection (Haar)", frame)

        # window debug (opsional)
        if debug:
            dbg = cv2.applyColorMap(proc, cv2.COLORMAP_JET)
            cv2.imshow("DEBUG - preprocessed gray", dbg)
            debug_window_open = True
        else:
            if debug_window_open:
                cv2.destroyWindow("DEBUG - preprocessed gray")
                debug_window_open = False

        key = cv2.waitKey(1) & 0xFF
        if key in (27, ord('q')):
            break
        if key == ord('d'):
            debug = not debug

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
