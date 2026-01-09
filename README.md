# Automatic Number Plate Detection (Indian Vehicles)

This project detects an Indian vehicle number plate from an image using
OpenCV for image processing and Tesseract OCR for text recognition.

The system:
- Detects the number plate using contours
- Crops the plate region
- Applies preprocessing for better OCR
- Extracts the vehicle number using pytesseract

---

## 📂 Project Structure

project/
│
├── images/
│ ├── img1.jpg
│ ├── img2.jpg
│ └── img3.jpg
│
├── auto_num_detect.py
├── requirements.txt
└── README.md