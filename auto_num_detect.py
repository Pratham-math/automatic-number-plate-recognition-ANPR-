import cv2
import ctypes
import pytesseract
import re
import numpy as np

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def center_window(win_name, img):
    h, w = img.shape[:2]
    user32 = ctypes.windll.user32
    screen_w = user32.GetSystemMetrics(0)
    screen_h = user32.GetSystemMetrics(1)
    x = (screen_w - w) // 2
    y = (screen_h - h) // 2
    cv2.moveWindow(win_name, x, y)

img = cv2.imread('images/img2.jpg')
if img is None:
    print("image not found")
    exit()

gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
gray = cv2.bilateralFilter(gray, 11, 17, 17)

edged = cv2.Canny(gray, 50, 200)

contours, _ = cv2.findContours(
    edged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
)

contours = sorted(contours, key=cv2.contourArea, reverse=True)

plate_cnt = None
for c in contours:
    peri = cv2.arcLength(c, True)
    approx = cv2.approxPolyDP(c, 0.02 * peri, True)
    if len(approx) == 4:
        plate_cnt = approx
        break

if plate_cnt is None:
    print("number plate not detected")
    exit()

x, y, w, h = cv2.boundingRect(plate_cnt)
plate_img = gray[y:y+h, x:x+w]

if plate_img.size == 0:
    print("empty plate image")
    exit()

plate_img = cv2.resize(
    plate_img, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC
)

plate_img = cv2.adaptiveThreshold(
    plate_img, 255,
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY,
    11, 2
)

kernel = np.ones((3, 3), np.uint8)
plate_img = cv2.morphologyEx(
    plate_img, cv2.MORPH_CLOSE, kernel
)

config = (
    "--oem 3 --psm 7 "
    "-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
)

text = pytesseract.image_to_string(plate_img, config=config)
text = re.sub(r'[^A-Z0-9]', '', text)

match = re.search(
    r'[A-Z]{2}[0-9]{1,2}[A-Z]{1,2}[0-9]{3,4}', text
)

if match:
    text = match.group()
else:
    text = "not readable"

print("vehicle number:", text)
import os

if not os.path.exists("results"):
    os.mkdir("results")

cv2.imwrite("results/plate.png", plate_img)

with open("results/result.txt", "w") as f:
    f.write("vehicle number: " + text)

cv2.namedWindow('Number Plate', cv2.WINDOW_NORMAL)
cv2.imshow('Number Plate', plate_img)
cv2.waitKey(1)
center_window('Number Plate', plate_img)
cv2.waitKey(0)
cv2.destroyAllWindows()
