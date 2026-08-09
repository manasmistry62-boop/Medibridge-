import cv2
import os

from paddleocr import PaddleOCR


# ============================================================
# INITIALIZE OCR
# ============================================================

ocr = PaddleOCR(
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
    engine="paddle"
)


# ============================================================
# IMAGE PREPROCESSING
# ============================================================

def preprocess_image(image_path: str):

    image = cv2.imread(image_path)

    if image is None:
        raise ValueError(
            "Unable to read prescription image."
        )


    # --------------------------------------------------------
    # Resize small images
    # --------------------------------------------------------

    height, width = image.shape[:2]

    if width < 1600:

        scale = 1600 / width

        image = cv2.resize(
            image,
            None,
            fx=scale,
            fy=scale,
            interpolation=cv2.INTER_CUBIC
        )


    # --------------------------------------------------------
    # Grayscale
    # --------------------------------------------------------

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )


    # --------------------------------------------------------
    # Improve contrast
    # --------------------------------------------------------

    clahe = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    )

    enhanced = clahe.apply(gray)


    # --------------------------------------------------------
    # Noise reduction
    # --------------------------------------------------------

    denoised = cv2.fastNlMeansDenoising(
        enhanced,
        None,
        10,
        7,
        21
    )


    # --------------------------------------------------------
    # Save processed image
    # --------------------------------------------------------

    processed_path = (
        image_path.rsplit(".", 1)[0]
        + "_processed.jpg"
    )

    cv2.imwrite(
        processed_path,
        denoised
    )


    return processed_path


# ============================================================
# OCR
# ============================================================

def extract_text_from_image(
    image_path: str
):

    processed_path = preprocess_image(
        image_path
    )


    results = ocr.predict(
        processed_path
    )


    extracted_lines = []


    for result in results:

        data = result.json


        if isinstance(data, str):

            import json

            data = json.loads(data)


        if isinstance(data, dict):

            res = data.get(
                "res",
                data
            )


            texts = res.get(
                "rec_texts",
                []
            )


            scores = res.get(
                "rec_scores",
                []
            )


            for index, text in enumerate(
                texts
            ):

                score = (
                    scores[index]
                    if index < len(scores)
                    else 0
                )


                if text and text.strip():

                    extracted_lines.append({

                        "text":
                            text.strip(),

                        "confidence":
                            float(score)

                    })


    return extracted_lines