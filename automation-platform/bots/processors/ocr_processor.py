"""
OCR Processor

Performs Optical Character Recognition on images and scanned PDFs
"""
import pytesseract
from PIL import Image
from pdf2image import convert_from_path
import cv2
import numpy as np
from typing import List, Optional, Dict
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class OCRProcessor:
    """
    OCR processor using Tesseract
    
    Handles image preprocessing and text extraction from images and PDFs
    """
    
    def __init__(self, language: str = 'eng+por', tesseract_path: Optional[str] = None):
        """
        Initialize OCR processor
        
        Args:
            language: Tesseract language (e.g., 'eng', 'por', 'eng+por')
            tesseract_path: Path to tesseract executable
        """
        self.language = language
        
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        logger.info(f"OCR Processor initialized with language: {language}")
    
    def preprocess_image(self, image_path: str, output_path: Optional[str] = None) -> np.ndarray:
        """
        Preprocess image for better OCR results
        
        Args:
            image_path: Path to input image
            output_path: Optional path to save preprocessed image
        
        Returns:
            Preprocessed image as numpy array
        """
        logger.info(f"Preprocessing image: {image_path}")
        
        # Read image
        img = cv2.imread(image_path)
        
        if img is None:
            raise ValueError(f"Could not read image: {image_path}")
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding to get binary image
        # Using Otsu's thresholding
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Noise removal using morphological operations
        kernel = np.ones((1, 1), np.uint8)
        processed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        processed = cv2.morphologyEx(processed, cv2.MORPH_OPEN, kernel)
        
        # Dilation to make text more prominent
        kernel = np.ones((2, 2), np.uint8)
        processed = cv2.dilate(processed, kernel, iterations=1)
        
        # Save preprocessed image if output path provided
        if output_path:
            cv2.imwrite(output_path, processed)
            logger.info(f"Preprocessed image saved to: {output_path}")
        
        return processed
    
    def extract_text_from_image(
        self,
        image_path: str,
        preprocess: bool = True,
        config: str = '--psm 6'
    ) -> str:
        """
        Extract text from image using OCR
        
        Args:
            image_path: Path to image file
            preprocess: Whether to preprocess image
            config: Tesseract configuration string
                    PSM modes:
                    0 = Orientation and script detection (OSD) only
                    1 = Automatic page segmentation with OSD
                    3 = Fully automatic page segmentation, but no OSD (Default)
                    4 = Assume a single column of text of variable sizes
                    6 = Assume a single uniform block of text
                    11 = Sparse text. Find as much text as possible
        
        Returns:
            Extracted text
        """
        logger.info(f"Extracting text from image: {image_path}")
        
        try:
            if preprocess:
                # Preprocess and use numpy array
                processed_img = self.preprocess_image(image_path)
                text = pytesseract.image_to_string(
                    processed_img,
                    lang=self.language,
                    config=config
                )
            else:
                # Use original image
                img = Image.open(image_path)
                text = pytesseract.image_to_string(
                    img,
                    lang=self.language,
                    config=config
                )
            
            logger.info(f"Extracted {len(text)} characters")
            return text
            
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            raise
    
    def process_pdf(
        self,
        pdf_path: str,
        dpi: int = 300,
        first_page: Optional[int] = None,
        last_page: Optional[int] = None
    ) -> str:
        """
        Extract text from scanned PDF using OCR
        
        Args:
            pdf_path: Path to PDF file
            dpi: DPI for PDF to image conversion (higher = better quality but slower)
            first_page: First page to process (1-indexed)
            last_page: Last page to process (1-indexed)
        
        Returns:
            Extracted text from all pages
        """
        logger.info(f"Processing PDF with OCR: {pdf_path}")
        
        try:
            # Convert PDF to images
            logger.info(f"Converting PDF to images at {dpi} DPI")
            images = convert_from_path(
                pdf_path,
                dpi=dpi,
                first_page=first_page,
                last_page=last_page
            )
            
            logger.info(f"Processing {len(images)} pages")
            
            all_text = []
            
            for i, image in enumerate(images, start=1):
                logger.info(f"Processing page {i}/{len(images)}")
                
                # Convert PIL Image to numpy array
                img_array = np.array(image)
                
                # Preprocess
                gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
                _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                
                # Extract text
                page_text = pytesseract.image_to_string(
                    binary,
                    lang=self.language,
                    config='--psm 6'
                )
                
                all_text.append(f"\n--- Page {i} ---\n{page_text}")
            
            full_text = "\n".join(all_text)
            logger.info(f"OCR complete. Extracted {len(full_text)} characters")
            
            return full_text
            
        except Exception as e:
            logger.error(f"PDF OCR failed: {e}")
            raise
    
    def extract_structured_data(self, image_path: str) -> Dict:
        """
        Extract structured data from image
        
        Args:
            image_path: Path to image
        
        Returns:
            Dictionary with detected data and bounding boxes
        """
        logger.info(f"Extracting structured data from: {image_path}")
        
        try:
            # Preprocess image
            img = self.preprocess_image(image_path)
            
            # Get detailed OCR data including bounding boxes
            data = pytesseract.image_to_data(
                img,
                lang=self.language,
                output_type=pytesseract.Output.DICT
            )
            
            # Filter out empty text
            structured_data = {
                'text': [],
                'confidence': [],
                'boxes': []
            }
            
            n_boxes = len(data['text'])
            for i in range(n_boxes):
                if int(data['conf'][i]) > 0:  # Only confident detections
                    text = data['text'][i].strip()
                    if text:
                        structured_data['text'].append(text)
                        structured_data['confidence'].append(data['conf'][i])
                        structured_data['boxes'].append({
                            'x': data['left'][i],
                            'y': data['top'][i],
                            'width': data['width'][i],
                            'height': data['height'][i]
                        })
            
            logger.info(f"Extracted {len(structured_data['text'])} text elements")
            
            return structured_data
            
        except Exception as e:
            logger.error(f"Structured data extraction failed: {e}")
            raise
    
    def detect_tables(self, image_path: str) -> List[List[str]]:
        """
        Detect and extract tables from image
        
        Args:
            image_path: Path to image
        
        Returns:
            List of detected tables (each table is a list of rows)
        """
        logger.info(f"Detecting tables in: {image_path}")
        
        # This is a simplified table detection
        # For production, consider using libraries like camelot or tabula
        
        try:
            # Get structured data
            data = self.extract_structured_data(image_path)
            
            # Group text by vertical position (y-coordinate)
            rows = {}
            for i, box in enumerate(data['boxes']):
                y = box['y']
                
                # Round y to nearest 10 pixels to group into rows
                row_key = round(y / 10) * 10
                
                if row_key not in rows:
                    rows[row_key] = []
                
                rows[row_key].append({
                    'text': data['text'][i],
                    'x': box['x']
                })
            
            # Sort rows by y-coordinate
            sorted_rows = sorted(rows.items())
            
            # Create table
            table = []
            for _, row_items in sorted_rows:
                # Sort items in row by x-coordinate
                sorted_items = sorted(row_items, key=lambda x: x['x'])
                row_text = [item['text'] for item in sorted_items]
                table.append(row_text)
            
            logger.info(f"Detected table with {len(table)} rows")
            
            return [table]  # Return as list of tables
            
        except Exception as e:
            logger.error(f"Table detection failed: {e}")
            return []
    
    def get_tesseract_version(self) -> str:
        """Get Tesseract version"""
        try:
            version = pytesseract.get_tesseract_version()
            return str(version)
        except Exception as e:
            return f"Unable to get version: {e}"


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    ocr = OCRProcessor(language='eng+por')
    
    print(f"Tesseract version: {ocr.get_tesseract_version()}")
    
    # Example: Process image
    image_path = "/path/to/scanned_document.png"
    
    if Path(image_path).exists():
        # Extract text
        text = ocr.extract_text_from_image(image_path)
        print(f"\nExtracted text:\n{text}")
        
        # Extract structured data
        data = ocr.extract_structured_data(image_path)
        print(f"\nDetected {len(data['text'])} text elements")
    else:
        print(f"Image not found: {image_path}")
